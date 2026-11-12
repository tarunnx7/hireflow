import uuid

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from hireflow.models.application import Application
from hireflow.models.candidate import Candidate
from hireflow.models.enums import InterviewStatus
from hireflow.models.interview import Interview
from hireflow.models.job import Job
from hireflow.schemas.interview import InterviewCreate, InterviewUpdate


async def create_interview(
    db: AsyncSession,
    interview_data: InterviewCreate,
    application: Application,
) -> Interview:
    interview = Interview(
        application_id=application.id,
        interview_type=interview_data.interview_type,
        scheduled_at=interview_data.scheduled_at,
        duration_minutes=interview_data.duration_minutes,
        meeting_url=(
            str(interview_data.meeting_url) if interview_data.meeting_url else None
        ),
    )

    db.add(interview)
    await db.flush()
    await db.refresh(interview)

    return interview


def _tenant_query(organization_id: uuid.UUID):
    return (
        select(Interview)
        .join(Application, Interview.application_id == Application.id)
        .join(Candidate, Application.candidate_id == Candidate.id)
        .join(Job, Application.job_id == Job.id)
        .where(
            Candidate.organization_id == organization_id,
            Job.organization_id == organization_id,
        )
    )


async def get_interview_by_id(
    db: AsyncSession,
    interview_id: uuid.UUID,
    organization_id: uuid.UUID,
) -> Interview | None:
    statement = _tenant_query(organization_id).where(Interview.id == interview_id)

    return await db.scalar(statement)


async def get_interviews(
    db: AsyncSession,
    organization_id: uuid.UUID,
    page: int = 1,
    page_size: int = 20,
    application_id: uuid.UUID | None = None,
    status: InterviewStatus | None = None,
):
    statement = _tenant_query(organization_id)
    count_statement = (
        select(func.count())
        .select_from(Interview)
        .join(Application, Interview.application_id == Application.id)
        .join(Candidate, Application.candidate_id == Candidate.id)
        .join(Job, Application.job_id == Job.id)
        .where(
            Candidate.organization_id == organization_id,
            Job.organization_id == organization_id,
        )
    )

    if application_id is not None:
        statement = statement.where(Interview.application_id == application_id)
        count_statement = count_statement.where(
            Interview.application_id == application_id
        )

    if status is not None:
        statement = statement.where(Interview.status == status)
        count_statement = count_statement.where(Interview.status == status)

    total = await db.scalar(count_statement)

    statement = (
        statement.order_by(Interview.scheduled_at.asc())
        .offset((page - 1) * page_size)
        .limit(page_size)
    )

    result = await db.scalars(statement)

    return list(result.all()), total or 0


async def update_interview(
    db: AsyncSession,
    interview: Interview,
    interview_data: InterviewUpdate,
) -> Interview:
    update_data = interview_data.model_dump(exclude_unset=True)

    if "meeting_url" in update_data and update_data["meeting_url"] is not None:
        update_data["meeting_url"] = str(update_data["meeting_url"])

    for field, value in update_data.items():
        setattr(interview, field, value)

    await db.flush()
    await db.refresh(interview)

    return interview


async def update_interview_status(
    db: AsyncSession,
    interview: Interview,
    status: InterviewStatus,
) -> Interview:
    interview.status = status

    await db.flush()
    await db.refresh(interview)

    return interview


async def update_interview_feedback(
    db: AsyncSession,
    interview: Interview,
    feedback: str,
) -> Interview:
    interview.feedback = feedback

    await db.flush()
    await db.refresh(interview)

    return interview
