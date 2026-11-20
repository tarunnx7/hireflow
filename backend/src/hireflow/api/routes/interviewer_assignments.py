from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from hireflow.core.authorization import require_recruiter
from hireflow.core.database import get_db
from hireflow.models.user import User
from hireflow.schemas.interviewer_assignment import (
    InterviewerAssignmentCreate,
    InterviewerAssignmentResponse,
)
from hireflow.services import interviewer_assignment_service

router = APIRouter(
    prefix="/interviews",
    tags=["Interviewer Assignments"],
)


@router.put(
    "/{interview_id}/interviewers",
    response_model=list[InterviewerAssignmentResponse],
)
async def assign_interviewers(
    interview_id: UUID,
    payload: InterviewerAssignmentCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_recruiter),
):
    try:
        assignments = await interviewer_assignment_service.assign_interviewers(
            db,
            interview_id,
            current_user.organization_id,
            payload,
        )

    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=str(exc),
        ) from exc

    if assignments is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Interview not found.",
        )

    return assignments


@router.get(
    "/{interview_id}/interviewers",
    response_model=list[InterviewerAssignmentResponse],
)
async def get_interviewers(
    interview_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_recruiter),
):
    assignments = await interviewer_assignment_service.get_assigned_interviewers(
        db,
        interview_id,
        current_user.organization_id,
    )

    if assignments is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Interview not found.",
        )

    return assignments
