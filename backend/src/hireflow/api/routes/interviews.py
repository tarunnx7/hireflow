import uuid
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from hireflow.core.authorization import (
    require_recruiter,
    require_recruitment_access,
)
from hireflow.core.database import get_db
from hireflow.core.organization import get_current_organization
from hireflow.models.enums import InterviewStatus
from hireflow.models.organization import Organization
from hireflow.schemas.interview import (
    InterviewCreate,
    InterviewFeedbackUpdate,
    InterviewResponse,
    InterviewStatusUpdate,
    InterviewUpdate,
)
from hireflow.services import interview_service

router = APIRouter(prefix="/interviews", tags=["Interviews"])

DBSession = Annotated[AsyncSession, Depends(get_db)]
CurrentOrganization = Annotated[
    Organization,
    Depends(get_current_organization),
]


@router.post(
    "/",
    response_model=InterviewResponse,
    status_code=status.HTTP_201_CREATED,
)
async def schedule_interview(
    payload: InterviewCreate,
    db: DBSession,
    organization: CurrentOrganization,
    _: dict = Depends(require_recruiter),
):
    try:
        return await interview_service.create_interview(
            db,
            payload,
            organization.id,
        )
    except ValueError as exc:
        message = str(exc)
        code = (
            status.HTTP_404_NOT_FOUND
            if message == "Application not found."
            else status.HTTP_409_CONFLICT
        )
        raise HTTPException(status_code=code, detail=message) from exc


@router.get("/")
async def list_interviews(
    db: DBSession,
    organization: CurrentOrganization,
    _: dict = Depends(require_recruitment_access),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    application_id: uuid.UUID | None = None,
    interview_status: InterviewStatus | None = Query(
        default=None,
        alias="status",
    ),
):
    interviews, total = await interview_service.list_interviews(
        db,
        organization.id,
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
    }


@router.get("/{interview_id}", response_model=InterviewResponse)
async def get_interview(
    interview_id: uuid.UUID,
    db: DBSession,
    organization: CurrentOrganization,
    _: dict = Depends(require_recruitment_access),
):
    interview = await interview_service.get_interview(
        db,
        interview_id,
        organization.id,
    )

    if interview is None:
        raise HTTPException(
            status_code=404,
            detail="Interview not found.",
        )

    return interview


@router.patch("/{interview_id}", response_model=InterviewResponse)
async def update_interview(
    interview_id: uuid.UUID,
    payload: InterviewUpdate,
    db: DBSession,
    organization: CurrentOrganization,
    _: dict = Depends(require_recruiter),
):
    interview = await interview_service.update_interview(
        db,
        interview_id,
        organization.id,
        payload,
    )

    if interview is None:
        raise HTTPException(status_code=404, detail="Interview not found.")

    return interview


@router.patch(
    "/{interview_id}/status",
    response_model=InterviewResponse,
)
async def update_interview_status(
    interview_id: uuid.UUID,
    payload: InterviewStatusUpdate,
    db: DBSession,
    organization: CurrentOrganization,
    _: dict = Depends(require_recruiter),
):
    try:
        interview = await interview_service.change_interview_status(
            db,
            interview_id,
            organization.id,
            payload.status,
        )
    except ValueError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc

    if interview is None:
        raise HTTPException(status_code=404, detail="Interview not found.")

    return interview


@router.patch(
    "/{interview_id}/feedback",
    response_model=InterviewResponse,
)
async def update_interview_feedback(
    interview_id: uuid.UUID,
    payload: InterviewFeedbackUpdate,
    db: DBSession,
    organization: CurrentOrganization,
    _: dict = Depends(require_recruiter),
):
    try:
        interview = await interview_service.add_interview_feedback(
            db,
            interview_id,
            organization.id,
            payload.feedback,
        )
    except ValueError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc

    if interview is None:
        raise HTTPException(status_code=404, detail="Interview not found.")

    return interview
