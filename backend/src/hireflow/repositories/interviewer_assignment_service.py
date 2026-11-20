from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from hireflow.repositories import interviewer_assignment_repository
from hireflow.schemas.interviewer_assignment import (
    InterviewerAssignmentCreate,
)


async def assign_interviewers(
    db: AsyncSession,
    interview_id: UUID,
    organization_id: UUID,
    assignment_data: InterviewerAssignmentCreate,
):
    user_ids = list(dict.fromkeys(assignment_data.user_ids))

    if not user_ids:
        raise ValueError("At least one interviewer must be assigned.")

    interview = await interviewer_assignment_repository.get_interview(
        db,
        interview_id,
        organization_id,
    )

    if interview is None:
        return None

    users = await interviewer_assignment_repository.get_organization_users(
        db,
        user_ids,
        organization_id,
    )

    if len(users) != len(user_ids):
        raise ValueError(
            "One or more interviewers do not belong to this organization "
            "or are inactive."
        )

    try:
        assignments = await interviewer_assignment_repository.replace_assignments(
            db,
            interview_id,
            organization_id,
            user_ids,
        )

        await db.commit()

        return assignments

    except Exception:
        await db.rollback()
        raise


async def get_assigned_interviewers(
    db: AsyncSession,
    interview_id: UUID,
    organization_id: UUID,
):
    interview = await interviewer_assignment_repository.get_interview(
        db,
        interview_id,
        organization_id,
    )

    if interview is None:
        return None

    return await interviewer_assignment_repository.get_assignments(
        db,
        interview_id,
        organization_id,
    )
