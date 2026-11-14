from math import ceil
from uuid import UUID

from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from hireflow.repositories import application_repository, candidate_repository
from hireflow.repositories.public_repository import PublicRepository
from hireflow.schemas.application import ApplicationCreate
from hireflow.schemas.candidate import CandidateCreate
from hireflow.schemas.public import (
    PublicApplicationRequest,
    PublicJobListResponse,
    PublicJobResponse,
    PublicOrganizationResponse,
)


class PublicService:
    def __init__(self, repository: PublicRepository) -> None:
        self.repository = repository

    async def get_organization(
        self,
        slug: str,
    ) -> PublicOrganizationResponse:
        organization = await self.repository.get_organization_by_slug(slug)

        if organization is None:
            raise ValueError("Organization not found")

        return PublicOrganizationResponse.model_validate(organization)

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

    async def submit_application(
        self,
        db: AsyncSession,
        organization_slug: str,
        job_id: UUID,
        application_data: PublicApplicationRequest,
    ):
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
            await db.refresh(application)

            return application

        except IntegrityError as exc:
            await db.rollback()
            raise ValueError(
                "An application for this candidate and job already exists."
            ) from exc

        except Exception:
            await db.rollback()
            raise
