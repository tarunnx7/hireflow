from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from hireflow.models.enums import EmploymentType, JobStatus
from hireflow.models.job import Job
from hireflow.repositories import job_repository
from hireflow.schemas.job import JobCreate, JobUpdate


async def create_job(
    db: AsyncSession,
    job_data: JobCreate,
    organization_id: UUID,
) -> Job:
    try:
        job = await job_repository.create_job(
            db=db,
            job_data=job_data,
            organization_id=organization_id,
        )

        await db.commit()
        await db.refresh(job)

        return job

    except Exception:
        await db.rollback()
        raise


async def get_job(
    db: AsyncSession,
    job_id: UUID,
    organization_id: UUID,
) -> Job | None:
    return await job_repository.get_job_by_id(
        db=db,
        job_id=job_id,
        organization_id=organization_id,
    )


async def list_jobs(
    db: AsyncSession,
    organization_id: UUID,
    page: int = 1,
    page_size: int = 20,
    status: JobStatus | None = None,
    employment_type: EmploymentType | None = None,
    search: str | None = None,
    location: str | None = None,
) -> tuple[list[Job], int]:
    if page < 1:
        raise ValueError("Page must be greater than zero.")

    if not 1 <= page_size <= 100:
        raise ValueError("Page size must be between 1 and 100.")

    return await job_repository.get_jobs(
        db=db,
        organization_id=organization_id,
        page=page,
        page_size=page_size,
        status=status,
        employment_type=employment_type,
        search=search,
        location=location,
    )


async def update_job(
    db: AsyncSession,
    job_id: UUID,
    organization_id: UUID,
    job_data: JobUpdate,
) -> Job | None:
    job = await job_repository.get_job_by_id(
        db=db,
        job_id=job_id,
        organization_id=organization_id,
    )

    if job is None:
        return None

    update_data = job_data.model_dump(exclude_unset=True)

    min_salary = update_data.get("min_salary", job.min_salary)
    max_salary = update_data.get("max_salary", job.max_salary)

    if min_salary is not None and max_salary is not None and min_salary > max_salary:
        raise ValueError("Minimum salary cannot exceed maximum salary.")

    try:
        await job_repository.update_job(db, job, job_data)
        await db.commit()
        await db.refresh(job)

        return job

    except Exception:
        await db.rollback()
        raise


async def change_job_status(
    db: AsyncSession,
    job_id: UUID,
    organization_id: UUID,
    new_status: JobStatus,
) -> Job | None:
    job = await job_repository.get_job_by_id(
        db=db,
        job_id=job_id,
        organization_id=organization_id,
    )

    if job is None:
        return None

    allowed_transitions = {
        JobStatus.DRAFT: {JobStatus.OPEN, JobStatus.ARCHIVED},
        JobStatus.OPEN: {JobStatus.CLOSED, JobStatus.ARCHIVED},
        JobStatus.CLOSED: {JobStatus.OPEN, JobStatus.ARCHIVED},
        JobStatus.ARCHIVED: set(),
    }

    if new_status == job.status:
        return job

    if new_status not in allowed_transitions[job.status]:
        raise ValueError(
            f"Cannot change job status from {job.status.value} to {new_status.value}."
        )

    job.status = new_status

    try:
        await db.commit()
        await db.refresh(job)
        return job

    except Exception:
        await db.rollback()
        raise


async def publish_job(
    db: AsyncSession,
    job_id: UUID,
    organization_id: UUID,
) -> Job | None:
    return await change_job_status(
        db,
        job_id,
        organization_id,
        JobStatus.OPEN,
    )


async def close_job(
    db: AsyncSession,
    job_id: UUID,
    organization_id: UUID,
) -> Job | None:
    return await change_job_status(
        db,
        job_id,
        organization_id,
        JobStatus.CLOSED,
    )


async def archive_job(
    db: AsyncSession,
    job_id: UUID,
    organization_id: UUID,
) -> Job | None:
    return await change_job_status(
        db,
        job_id,
        organization_id,
        JobStatus.ARCHIVED,
    )
