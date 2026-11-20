from math import ceil
from uuid import UUID

from fastapi import UploadFile
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from hireflow.core import resume_storage
from hireflow.models.resume import Resume
from hireflow.repositories import (
    application_repository,
    candidate_repository,
    resume_repository,
)
from hireflow.repositories.public_repository import PublicRepository
from hireflow.schemas.application import ApplicationCreate
from hireflow.schemas.candidate import CandidateCreate
from hireflow.schemas.public import (
    PublicApplicationRequest,
    PublicGlobalJobListResponse,
    PublicGlobalJobResponse,
    PublicJobListResponse,
    PublicJobResponse,
    PublicOrganizationResponse,
)


class PublicService:
    def __init__(self, repository: PublicRepository) -> None:
        self.repository = repository

    # --------------------------------------------------
    # ORGANIZATION
    # --------------------------------------------------

    async def get_organization(
        self,
        slug: str,
    ) -> PublicOrganizationResponse:

        organization = await self.repository.get_organization_by_slug(slug)

        if organization is None:
            raise ValueError("Organization not found")

        return PublicOrganizationResponse.model_validate(organization)

    # --------------------------------------------------
    # ORGANIZATION-SPECIFIC JOBS
    # --------------------------------------------------

    async def list_jobs(
        self,
        organization_slug: str,
        page: int = 1,
        page_size: int = 10,
    ) -> PublicJobListResponse:

        organization = await self.repository.get_organization_by_slug(organization_slug)

        if organization is None:
            raise ValueError("Organization not found")

        jobs, total = await self.repository.list_open_jobs(
            organization_id=organization.id,
            page=page,
            page_size=page_size,
        )

        return PublicJobListResponse(
            items=[PublicJobResponse.model_validate(job) for job in jobs],
            total=total,
            page=page,
            page_size=page_size,
            total_pages=ceil(total / page_size) if total else 0,
        )

    async def get_job(
        self,
        organization_slug: str,
        job_id: UUID,
    ) -> PublicJobResponse:

        organization = await self.repository.get_organization_by_slug(organization_slug)

        if organization is None:
            raise ValueError("Organization not found")

        job = await self.repository.get_open_job(
            organization_id=organization.id,
            job_id=job_id,
        )

        if job is None:
            raise ValueError("Job not found")

        return PublicJobResponse.model_validate(job)

    # --------------------------------------------------
    # GLOBAL PUBLIC JOBS
    # --------------------------------------------------

    async def list_all_public_jobs(
        self,
        page: int = 1,
        page_size: int = 20,
    ) -> PublicGlobalJobListResponse:

        jobs, total = await self.repository.list_all_open_jobs(
            page=page,
            page_size=page_size,
        )

        items = []

        for job, organization in jobs:
            items.append(
                PublicGlobalJobResponse(
                    **PublicJobResponse.model_validate(job).model_dump(),
                    organization_name=organization.name,
                    organization_slug=organization.slug,
                )
            )

        return PublicGlobalJobListResponse(
            items=items,
            total=total,
            page=page,
            page_size=page_size,
            total_pages=ceil(total / page_size) if total else 0,
        )

    async def get_global_public_job(
        self,
        job_id: UUID,
    ) -> PublicGlobalJobResponse:

        result = await self.repository.get_global_open_job(job_id)

        if result is None:
            raise ValueError("Job not found")

        job, organization = result

        return PublicGlobalJobResponse(
            **PublicJobResponse.model_validate(job).model_dump(),
            organization_name=organization.name,
            organization_slug=organization.slug,
        )

    # --------------------------------------------------
    # PUBLIC APPLICATION SUBMISSION
    # --------------------------------------------------

    async def submit_application(
        self,
        db: AsyncSession,
        organization_slug: str,
        job_id: UUID,
        application_data: PublicApplicationRequest,
        resume: UploadFile,
    ):

        storage_key = None
        file_saved = False

        try:
            organization = await self.repository.get_organization_by_slug(
                organization_slug
            )

            if organization is None:
                raise ValueError("Organization not found.")

            job = await self.repository.get_open_job(
                organization_id=organization.id,
                job_id=job_id,
            )

            if job is None:
                raise ValueError("Job not found or no longer accepting applications.")

            candidate = await candidate_repository.get_candidate_by_email(
                db=db,
                email=str(application_data.email),
                organization_id=organization.id,
            )

            if candidate is None:
                candidate_data = CandidateCreate(
                    full_name=application_data.full_name,
                    email=application_data.email,
                    phone=application_data.phone,
                    linkedin_url=application_data.linkedin_url,
                )

                candidate = await candidate_repository.create_candidate(
                    db=db,
                    candidate_data=candidate_data,
                    organization_id=organization.id,
                )

            (
                content,
                filename,
                extension,
                checksum,
            ) = await resume_storage.read_and_validate_upload(resume)

            storage_key = resume_storage.generate_storage_key(
                organization.id,
                candidate.id,
                extension,
            )

            resume_record = Resume(
                organization_id=organization.id,
                candidate_id=candidate.id,
                version=await resume_repository.get_next_version(
                    db,
                    organization.id,
                    candidate.id,
                ),
                original_filename=filename,
                storage_key=storage_key,
                content_type=resume_storage.ALLOWED_CONTENT_TYPES[extension],
                file_extension=extension,
                file_size=len(content),
                checksum_sha256=checksum,
                is_current=True,
            )

            resume_storage.save_file(storage_key, content)
            file_saved = True

            await resume_repository.unset_current_resume(
                db,
                organization.id,
                candidate.id,
            )

            await resume_repository.create_resume(
                db,
                resume_record,
            )

            application_payload = ApplicationCreate(
                candidate_id=candidate.id,
                job_id=job.id,
                cover_letter=application_data.cover_letter,
            )

            application = await application_repository.create_application(
                db=db,
                application_data=application_payload,
                candidate=candidate,
                job=job,
            )

            await db.commit()

        except IntegrityError as exc:
            await db.rollback()

            if file_saved and storage_key:
                resume_storage.delete_file(storage_key)

            raise ValueError(
                "An application for this candidate and job already exists."
            ) from exc

        except Exception:
            await db.rollback()

            if file_saved and storage_key:
                resume_storage.delete_file(storage_key)

            raise

        await db.refresh(application)

        return application
