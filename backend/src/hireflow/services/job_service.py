from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from hireflow.models.enums import JobStatus
from hireflow.models.job import Job
from hireflow.repositories import job_repository
from hireflow.schemas.job import JobCreate, JobUpdate


async def create_job(
    db: AsyncSession,
    job_data: JobCreate,
    organization_id: UUID,
):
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
    except Exception:
        await db.rollback()
        raise

    return job


async def close_job(
    db: AsyncSession,
    job_id: UUID,
    organization_id: UUID,
) -> Job | None:
    job = await job_repository.get_job_by_id(
        db=db,
        job_id=job_id,
        organization_id=organization_id,
    )

    if job is None:
        return None

    job.status = JobStatus.CLOSED

    try:
        await db.commit()
        await db.refresh(job)
    except Exception:
        await db.rollback()
        raise

    return job
