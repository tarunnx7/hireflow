from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from hireflow.models.interview import Interview
from hireflow.models.interviewer_assignment import InterviewerAssignment
from hireflow.models.user import User


async def get_interview(
    db: AsyncSession,
    interview_id: UUID,
    organization_id: UUID,
) -> Interview | None:
    return await db.scalar(
        select(Interview)
        .join(
            __import__(
                "hireflow.models.application",
                fromlist=["Application"],
            ).Application,
            Interview.application_id
            == __import__(
                "hireflow.models.application",
                fromlist=["Application"],
            ).Application.id,
        )
        .join(
            __import__(
                "hireflow.models.candidate",
                fromlist=["Candidate"],
            ).Candidate,
            __import__(
                "hireflow.models.application",
                fromlist=["Application"],
            ).Application.candidate_id
            == __import__(
                "hireflow.models.candidate",
                fromlist=["Candidate"],
            ).Candidate.id,
        )
        .where(
            Interview.id == interview_id,
            __import__(
                "hireflow.models.candidate",
                fromlist=["Candidate"],
            ).Candidate.organization_id
            == organization_id,
        )
    )


async def get_organization_users(
    db: AsyncSession,
    user_ids: list[UUID],
    organization_id: UUID,
) -> list[User]:
    result = await db.scalars(
        select(User).where(
            User.id.in_(user_ids),
            User.organization_id == organization_id,
            User.is_active.is_(True),
        )
    )

    return list(result.all())


async def get_assignments(
    db: AsyncSession,
    interview_id: UUID,
    organization_id: UUID,
):
    result = await db.scalars(
        select(InterviewerAssignment).where(
            InterviewerAssignment.interview_id == interview_id,
            InterviewerAssignment.organization_id == organization_id,
        )
    )

    return list(result.all())


async def replace_assignments(
    db: AsyncSession,
    interview_id: UUID,
    organization_id: UUID,
    user_ids: list[UUID],
):
    existing = await get_assignments(
        db,
        interview_id,
        organization_id,
    )

    for assignment in existing:
        await db.delete(assignment)

    assignments = [
        InterviewerAssignment(
            organization_id=organization_id,
            interview_id=interview_id,
            user_id=user_id,
        )
        for user_id in user_ids
    ]

    db.add_all(assignments)
    await db.flush()

    return assignments
