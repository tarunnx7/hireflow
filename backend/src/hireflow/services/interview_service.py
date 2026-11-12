import uuid

from sqlalchemy.ext.asyncio import AsyncSession

from hireflow.models.enums import (
    ApplicationStatus,
    InterviewStatus,
)
from hireflow.repositories.application_repository import (
    get_application_by_id,
)
from hireflow.repositories.interview_repository import (
    create_interview as repository_create_interview,
)
from hireflow.repositories.interview_repository import (
    get_interview_by_id,
)
from hireflow.repositories.interview_repository import (
    get_interviews as repository_get_interviews,
)
from hireflow.repositories.interview_repository import (
    update_interview as repository_update_interview,
)
from hireflow.repositories.interview_repository import (
    update_interview_feedback as repository_update_feedback,
)
from hireflow.repositories.interview_repository import (
    update_interview_status as repository_update_status,
)
from hireflow.schemas.interview import InterviewCreate, InterviewUpdate


async def create_interview(
    db: AsyncSession,
    interview_data: InterviewCreate,
    organization_id: uuid.UUID,
):
    try:
        application = await get_application_by_id(
            db,
            interview_data.application_id,
            organization_id,
        )

        if application is None:
            raise ValueError("Application not found.")

        if application.status in {
            ApplicationStatus.REJECTED,
            ApplicationStatus.WITHDRAWN,
        }:
            raise ValueError("Cannot schedule an interview for this application.")

        interview = await repository_create_interview(
            db,
            interview_data,
            application,
        )

        await db.commit()
        await db.refresh(interview)

        return interview

    except Exception:
        await db.rollback()
        raise


async def get_interview(
    db: AsyncSession,
    interview_id: uuid.UUID,
    organization_id: uuid.UUID,
):
    return await get_interview_by_id(
        db,
        interview_id,
        organization_id,
    )


async def list_interviews(
    db: AsyncSession,
    organization_id: uuid.UUID,
    page: int = 1,
    page_size: int = 20,
    application_id: uuid.UUID | None = None,
    status: InterviewStatus | None = None,
):
    if page < 1:
        raise ValueError("Page must be at least 1.")

    if not 1 <= page_size <= 100:
        raise ValueError("Page size must be between 1 and 100.")

    return await repository_get_interviews(
        db,
        organization_id,
        page,
        page_size,
        application_id,
        status,
    )


async def update_interview(
    db: AsyncSession,
    interview_id: uuid.UUID,
    organization_id: uuid.UUID,
    interview_data: InterviewUpdate,
):
    interview = await get_interview_by_id(
        db,
        interview_id,
        organization_id,
    )

    if interview is None:
        return None

    try:
        interview = await repository_update_interview(
            db,
            interview,
            interview_data,
        )

        await db.commit()
        await db.refresh(interview)

        return interview

    except Exception:
        await db.rollback()
        raise


async def change_interview_status(
    db: AsyncSession,
    interview_id: uuid.UUID,
    organization_id: uuid.UUID,
    status: InterviewStatus,
):
    interview = await get_interview_by_id(
        db,
        interview_id,
        organization_id,
    )

    if interview is None:
        return None

    if interview.status != InterviewStatus.SCHEDULED:
        raise ValueError("Only scheduled interviews can be completed or cancelled.")

    try:
        interview = await repository_update_status(
            db,
            interview,
            status,
        )

        await db.commit()
        await db.refresh(interview)

        return interview

    except Exception:
        await db.rollback()
        raise


async def add_interview_feedback(
    db: AsyncSession,
    interview_id: uuid.UUID,
    organization_id: uuid.UUID,
    feedback: str,
):
    interview = await get_interview_by_id(
        db,
        interview_id,
        organization_id,
    )

    if interview is None:
        return None

    if interview.status != InterviewStatus.COMPLETED:
        raise ValueError("Feedback can only be submitted for completed interviews.")

    try:
        interview = await repository_update_feedback(
            db,
            interview,
            feedback,
        )

        await db.commit()
        await db.refresh(interview)

        return interview

    except Exception:
        await db.rollback()
        raise
