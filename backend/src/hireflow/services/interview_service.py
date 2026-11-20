from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from hireflow.models.enums import ApplicationStatus, InterviewStatus
from hireflow.repositories import interview_repository
from hireflow.schemas.interview import InterviewCreate, InterviewUpdate


async def create_interview(
    db: AsyncSession,
    interview_data: InterviewCreate,
    organization_id: UUID,
):
    try:
        application = await interview_repository.get_application_for_interview(
            db,
            interview_data.application_id,
            organization_id,
        )

        if application is None:
            raise ValueError("Application not found.")

        if application.status in {
            ApplicationStatus.REJECTED,
            ApplicationStatus.WITHDRAWN,
            ApplicationStatus.HIRED,
        }:
            raise ValueError("Cannot schedule an interview for this application.")

        interview = await interview_repository.create_interview(
            db,
            interview_data,
        )

        await db.commit()
        await db.refresh(interview)

        return interview

    except Exception:
        await db.rollback()
        raise


async def get_interview(
    db: AsyncSession,
    interview_id: UUID,
    organization_id: UUID,
):
    return await interview_repository.get_interview_by_id(
        db,
        interview_id,
        organization_id,
    )


async def list_interviews(
    db: AsyncSession,
    organization_id: UUID,
    page: int = 1,
    page_size: int = 20,
    application_id: UUID | None = None,
    interview_status: InterviewStatus | None = None,
):
    if page < 1:
        raise ValueError("Page must be at least 1.")

    if not 1 <= page_size <= 100:
        raise ValueError("Page size must be between 1 and 100.")

    return await interview_repository.get_interviews(
        db,
        organization_id,
        page,
        page_size,
        application_id,
        interview_status,
    )


async def update_interview(
    db: AsyncSession,
    interview_id: UUID,
    organization_id: UUID,
    interview_data: InterviewUpdate,
):
    interview = await get_interview(db, interview_id, organization_id)

    if interview is None:
        return None

    if interview.status != InterviewStatus.SCHEDULED:
        raise ValueError("Only scheduled interviews can be rescheduled.")

    try:
        interview = await interview_repository.update_interview(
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
    interview_id: UUID,
    organization_id: UUID,
    new_status: InterviewStatus,
):
    interview = await get_interview(db, interview_id, organization_id)

    if interview is None:
        return None

    if interview.status != InterviewStatus.SCHEDULED:
        raise ValueError("Only scheduled interviews can be completed or cancelled.")

    if new_status not in {
        InterviewStatus.COMPLETED,
        InterviewStatus.CANCELLED,
    }:
        raise ValueError("Invalid interview status transition.")

    try:
        interview = await interview_repository.update_interview_status(
            db,
            interview,
            new_status,
        )

        await db.commit()
        await db.refresh(interview)

        return interview

    except Exception:
        await db.rollback()
        raise


async def add_interview_feedback(
    db: AsyncSession,
    interview_id: UUID,
    organization_id: UUID,
    feedback: str,
):
    interview = await get_interview(db, interview_id, organization_id)

    if interview is None:
        return None

    if interview.status != InterviewStatus.COMPLETED:
        raise ValueError("Feedback can only be submitted for completed interviews.")

    try:
        interview = await interview_repository.update_interview_feedback(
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
