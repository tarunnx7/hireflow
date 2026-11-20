from math import ceil
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from hireflow.core.authorization import (
    require_recruiter,
    require_recruitment_access,
)
from hireflow.core.database import get_db
from hireflow.models.enums import InterviewStatus
from hireflow.models.user import User
from hireflow.schemas.interview import (
    InterviewCreate,
    InterviewFeedbackUpdate,
    InterviewListResponse,
    InterviewResponse,
    InterviewStatusUpdate,
    InterviewUpdate,
)
from hireflow.services import interview_service

router = APIRouter(prefix="/interviews", tags=["Interviews"])


@router.post(
    "/",
    response_model=InterviewResponse,
    status_code=status.HTTP_201_CREATED,
)
async def schedule_interview(
    payload: InterviewCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_recruiter),
):
    try:
        return await interview_service.create_interview(
            db,
            payload,
            current_user.organization_id,
        )
    except ValueError as exc:
        code = (
            status.HTTP_404_NOT_FOUND
            if str(exc) == "Application not found."
            else status.HTTP_409_CONFLICT
        )
        raise HTTPException(status_code=code, detail=str(exc)) from exc


@router.get("/", response_model=InterviewListResponse)
async def list_interviews(
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    application_id: UUID | None = None,
    interview_status: InterviewStatus | None = Query(
        default=None,
        alias="status",
    ),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_recruitment_access),
):
    interviews, total = await interview_service.list_interviews(
        db,
        current_user.organization_id,
        page,
        page_size,
        application_id,
        interview_status,
    )

    return {
        "items": interviews,
        "total": total,
        "page": page,
        "page_size": page_size,
        "total_pages": ceil(total / page_size) if total else 0,
    }


@router.get("/{interview_id}", response_model=InterviewResponse)
async def get_interview(
    interview_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_recruitment_access),
):
    interview = await interview_service.get_interview(
        db,
        interview_id,
        current_user.organization_id,
    )

    if interview is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Interview not found.",
        )

    return interview


@router.patch("/{interview_id}", response_model=InterviewResponse)
async def update_interview(
    interview_id: UUID,
    payload: InterviewUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_recruiter),
):
    try:
        interview = await interview_service.update_interview(
            db,
            interview_id,
            current_user.organization_id,
            payload,
        )
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(exc),
        ) from exc

    if interview is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Interview not found.",
        )

    return interview


@router.patch(
    "/{interview_id}/status",
    response_model=InterviewResponse,
)
async def update_interview_status(
    interview_id: UUID,
    payload: InterviewStatusUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_recruiter),
):
    try:
        interview = await interview_service.change_interview_status(
            db,
            interview_id,
            current_user.organization_id,
            payload.status,
        )
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(exc),
        ) from exc

    if interview is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Interview not found.",
        )

    return interview


@router.patch(
    "/{interview_id}/feedback",
    response_model=InterviewResponse,
)
async def update_interview_feedback(
    interview_id: UUID,
    payload: InterviewFeedbackUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_recruiter),
):
    try:
        interview = await interview_service.add_interview_feedback(
            db,
            interview_id,
            current_user.organization_id,
            payload.feedback,
        )
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(exc),
        ) from exc

    if interview is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Interview not found.",
        )

    return interview
