from math import ceil
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from hireflow.core.authorization import (
    require_recruiter,
    require_recruitment_access,
)
from hireflow.core.database import get_db
from hireflow.models.enums import ApplicationStatus
from hireflow.models.user import User
from hireflow.schemas.application import (
    ApplicationCreate,
    ApplicationListResponse,
    ApplicationResponse,
    ApplicationUpdate,
)
from hireflow.services import application_service

router = APIRouter(
    prefix="/applications",
    tags=["Applications"],
)


@router.post(
    "/",
    response_model=ApplicationResponse,
    status_code=status.HTTP_201_CREATED,
)
async def create_application(
    application_data: ApplicationCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_recruiter),
):
    try:
        return await application_service.create_application(
            db=db,
            application_data=application_data,
            organization_id=current_user.organization_id,
        )

    except ValueError as exc:
        message = str(exc)

        error_status = (
            status.HTTP_404_NOT_FOUND
            if message in {"Candidate not found.", "Job not found."}
            else status.HTTP_409_CONFLICT
        )

        raise HTTPException(
            status_code=error_status,
            detail=message,
        ) from exc


@router.get("/", response_model=ApplicationListResponse)
async def list_applications(
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    job_id: UUID | None = None,
    application_status: ApplicationStatus | None = Query(
        default=None,
        alias="status",
    ),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_recruitment_access),
):
    applications, total = await application_service.list_applications(
        db=db,
        organization_id=current_user.organization_id,
        page=page,
        page_size=page_size,
        job_id=job_id,
        application_status=application_status,
    )

    return {
        "items": applications,
        "total": total,
        "page": page,
        "page_size": page_size,
        "total_pages": ceil(total / page_size) if total else 0,
    }


@router.get("/{application_id}", response_model=ApplicationResponse)
async def get_application(
    application_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_recruitment_access),
):
    application = await application_service.get_application(
        db=db,
        application_id=application_id,
        organization_id=current_user.organization_id,
    )

    if application is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Application not found.",
        )

    return application


@router.patch(
    "/{application_id}",
    response_model=ApplicationResponse,
)
async def update_application(
    application_id: UUID,
    application_data: ApplicationUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_recruiter),
):
    try:
        application = await application_service.update_application(
            db=db,
            application_id=application_id,
            organization_id=current_user.organization_id,
            application_data=application_data,
        )

    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=str(exc),
        ) from exc

    if application is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Application not found.",
        )

    return application
