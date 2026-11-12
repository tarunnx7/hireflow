from uuid import UUID

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from hireflow.models.application import Application
from hireflow.models.candidate import Candidate
from hireflow.models.job import Job
from hireflow.schemas.application import ApplicationCreate, ApplicationUpdate


async def create_application(
    db: AsyncSession,
    application_data: ApplicationCreate,
    candidate: Candidate,
    job: Job,
) -> Application:
    application = Application(
        candidate_id=candidate.id,
        job_id=job.id,
        cover_letter=application_data.cover_letter,
    )

    db.add(application)
    await db.flush()
    await db.refresh(application)

    return application


async def get_application_by_id(
    db: AsyncSession,
    application_id: UUID,
    organization_id: UUID,
) -> Application | None:
    statement = (
        select(Application)
        .join(Candidate, Application.candidate_id == Candidate.id)
        .join(Job, Application.job_id == Job.id)
        .where(
            Application.id == application_id,
            Candidate.organization_id == organization_id,
            Job.organization_id == organization_id,
        )
    )

    return await db.scalar(statement)


async def get_applications(
    db: AsyncSession,
    organization_id: UUID,
    page: int = 1,
    page_size: int = 20,
    job_id: UUID | None = None,
    application_status=None,
) -> tuple[list[Application], int]:

    statement = (
        select(Application)
        .join(Candidate, Application.candidate_id == Candidate.id)
        .join(Job, Application.job_id == Job.id)
        .where(
            Candidate.organization_id == organization_id,
            Job.organization_id == organization_id,
        )
    )

    count_statement = (
        select(func.count())
        .select_from(Application)
        .join(Candidate, Application.candidate_id == Candidate.id)
        .join(Job, Application.job_id == Job.id)
        .where(
            Candidate.organization_id == organization_id,
            Job.organization_id == organization_id,
        )
    )

    if job_id is not None:
        statement = statement.where(Application.job_id == job_id)
        count_statement = count_statement.where(Application.job_id == job_id)

    if application_status is not None:
        statement = statement.where(Application.status == application_status)
        count_statement = count_statement.where(
            Application.status == application_status
        )

    total = await db.scalar(count_statement)

    statement = (
        statement.order_by(Application.applied_at.desc())
        .offset((page - 1) * page_size)
        .limit(page_size)
    )

    result = await db.scalars(statement)

    return list(result.all()), total or 0


async def update_application(
    db: AsyncSession,
    application: Application,
    application_data: ApplicationUpdate,
) -> Application:

    update_data = application_data.model_dump(exclude_unset=True)

    for field, value in update_data.items():
        setattr(application, field, value)

    await db.flush()
    await db.refresh(application)

    return application
