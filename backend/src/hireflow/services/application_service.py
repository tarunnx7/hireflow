from uuid import UUID

from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from hireflow.models.enums import ApplicationStatus, JobStatus
from hireflow.repositories import application_repository
from hireflow.repositories.candidate_repository import get_candidate_by_id
from hireflow.repositories.job_repository import get_job_by_id
from hireflow.schemas.application import ApplicationCreate, ApplicationUpdate


async def create_application(
    db: AsyncSession,
    application_data: ApplicationCreate,
    organization_id: UUID,
):
    try:
        candidate = await get_candidate_by_id(
            db=db,
            candidate_id=application_data.candidate_id,
            organization_id=organization_id,
        )

        if candidate is None:
            raise ValueError("Candidate not found.")

        job = await get_job_by_id(
            db=db,
            job_id=application_data.job_id,
            organization_id=organization_id,
        )

        if job is None:
            raise ValueError("Job not found.")

        if job.status != JobStatus.OPEN:
            raise ValueError("Applications are not accepted for this job.")

        application = await application_repository.create_application(
            db=db,
            application_data=application_data,
            candidate=candidate,
            job=job,
        )

        await db.commit()
        await db.refresh(application)

        return application

    except IntegrityError as exc:
        await db.rollback()
        raise ValueError("This candidate has already applied to this job.") from exc

    except Exception:
        await db.rollback()
        raise


async def get_application(
    db: AsyncSession,
    application_id: UUID,
    organization_id: UUID,
):
    return await application_repository.get_application_by_id(
        db=db,
        application_id=application_id,
        organization_id=organization_id,
    )


async def list_applications(
    db: AsyncSession,
    organization_id: UUID,
    page: int = 1,
    page_size: int = 20,
    job_id: UUID | None = None,
    application_status: ApplicationStatus | None = None,
):
    if page < 1:
        raise ValueError("Page must be greater than or equal to 1.")

    if not 1 <= page_size <= 100:
        raise ValueError("Page size must be between 1 and 100.")

    return await application_repository.get_applications(
        db=db,
        organization_id=organization_id,
        page=page,
        page_size=page_size,
        job_id=job_id,
        application_status=application_status,
    )


async def update_application(
    db: AsyncSession,
    application_id: UUID,
    organization_id: UUID,
    application_data: ApplicationUpdate,
):
    try:
        application = await application_repository.get_application_by_id(
            db=db,
            application_id=application_id,
            organization_id=organization_id,
        )

        if application is None:
            return None

        update_data = application_data.model_dump(exclude_unset=True)

        new_status = update_data.get("status")

        if new_status is not None and new_status != application.status:
            allowed_transitions = {
                ApplicationStatus.APPLIED: {
                    ApplicationStatus.SCREENING,
                    ApplicationStatus.REJECTED,
                    ApplicationStatus.WITHDRAWN,
                },
                ApplicationStatus.SCREENING: {
                    ApplicationStatus.SHORTLISTED,
                    ApplicationStatus.REJECTED,
                    ApplicationStatus.WITHDRAWN,
                },
                ApplicationStatus.SHORTLISTED: {
                    ApplicationStatus.INTERVIEW,
                    ApplicationStatus.REJECTED,
                    ApplicationStatus.WITHDRAWN,
                },
                ApplicationStatus.INTERVIEW: {
                    ApplicationStatus.OFFERED,
                    ApplicationStatus.REJECTED,
                    ApplicationStatus.WITHDRAWN,
                },
                ApplicationStatus.OFFERED: {
                    ApplicationStatus.HIRED,
                    ApplicationStatus.REJECTED,
                    ApplicationStatus.WITHDRAWN,
                },
                ApplicationStatus.HIRED: set(),
                ApplicationStatus.REJECTED: set(),
                ApplicationStatus.WITHDRAWN: set(),
            }

            if new_status not in allowed_transitions[application.status]:
                raise ValueError(
                    f"Invalid application status transition: "
                    f"{application.status.value} to {new_status.value}."
                )

        await application_repository.update_application(
            db=db,
            application=application,
            application_data=application_data,
        )

        await db.commit()
        await db.refresh(application)

        return application

    except Exception:
        await db.rollback()
        raise
