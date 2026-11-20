from uuid import UUID

from sqlalchemy import func, or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from hireflow.models.enums import EmploymentType, JobStatus
from hireflow.models.job import Job
from hireflow.repositories.base import apply_organization_scope
from hireflow.schemas.job import JobCreate, JobUpdate


async def create_job(
    db: AsyncSession,
    job_data: JobCreate,
    organization_id: UUID,
) -> Job:
    job = Job(
        **job_data.model_dump(),
        organization_id=organization_id,
    )

    db.add(job)
    await db.flush()
    await db.refresh(job)

    return job


async def get_job_by_id(
    db: AsyncSession,
    job_id: UUID,
    organization_id: UUID,
) -> Job | None:
    statement = apply_organization_scope(
        select(Job).where(Job.id == job_id),
        Job,
        organization_id,
    )

    return await db.scalar(statement)


async def get_jobs(
    db: AsyncSession,
    organization_id: UUID,
    page: int = 1,
    page_size: int = 20,
    status: JobStatus | None = None,
    employment_type: EmploymentType | None = None,
    search: str | None = None,
    location: str | None = None,
) -> tuple[list[Job], int]:
    statement = apply_organization_scope(
        select(Job),
        Job,
        organization_id,
    )

    count_statement = apply_organization_scope(
        select(func.count()).select_from(Job),
        Job,
        organization_id,
    )

    filters = []

    if status is not None:
        filters.append(Job.status == status)

    if employment_type is not None:
        filters.append(Job.employment_type == employment_type)

    if search:
        term = f"%{search.strip()}%"
        filters.append(
            or_(
                Job.title.ilike(term),
                Job.description.ilike(term),
            )
        )

    if location:
        filters.append(Job.location.ilike(f"%{location.strip()}%"))

    if filters:
        statement = statement.where(*filters)
        count_statement = count_statement.where(*filters)

    total = await db.scalar(count_statement)

    statement = (
        statement.order_by(Job.created_at.desc(), Job.id.desc())
        .offset((page - 1) * page_size)
        .limit(page_size)
    )

    result = await db.scalars(statement)

    return list(result.all()), total or 0


async def update_job(
    db: AsyncSession,
    job: Job,
    job_data: JobUpdate,
) -> Job:
    update_data = job_data.model_dump(exclude_unset=True)

    for field, value in update_data.items():
        setattr(job, field, value)

    await db.flush()
    await db.refresh(job)

    return job
