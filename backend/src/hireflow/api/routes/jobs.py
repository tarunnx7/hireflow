from math import ceil
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from hireflow.core.authorization import (
    require_recruiter,
    require_recruitment_access,
)
from hireflow.core.database import get_db
from hireflow.models.enums import JobStatus
from hireflow.models.user import User
from hireflow.schemas.job import JobCreate, JobResponse, JobUpdate
from hireflow.services import job_service

router = APIRouter(prefix="/jobs", tags=["Jobs"])


@router.post(
    "/",
    response_model=JobResponse,
    status_code=status.HTTP_201_CREATED,
)
async def create_job(
    job_data: JobCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_recruiter),
):
    return await job_service.create_job(
        db=db,
        job_data=job_data,
        organization_id=current_user.organization_id,
    )


@router.get("/")
async def list_jobs(
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    job_status: JobStatus | None = Query(default=None, alias="status"),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_recruitment_access),
):
    jobs, total = await job_service.list_jobs(
        db=db,
        organization_id=current_user.organization_id,
        page=page,
        page_size=page_size,
        status=job_status,
    )

    return {
        "items": [JobResponse.model_validate(job) for job in jobs],
        "total": total,
        "page": page,
        "page_size": page_size,
        "total_pages": ceil(total / page_size) if total else 0,
    }


@router.get("/{job_id}", response_model=JobResponse)
async def get_job(
    job_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_recruitment_access),
):
    job = await job_service.get_job(
        db=db,
        job_id=job_id,
        organization_id=current_user.organization_id,
    )

    if job is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Job not found.",
        )

    return job


@router.patch("/{job_id}", response_model=JobResponse)
async def update_job(
    job_id: UUID,
    job_data: JobUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_recruiter),
):
    job = await job_service.update_job(
        db=db,
        job_id=job_id,
        organization_id=current_user.organization_id,
        job_data=job_data,
    )

    if job is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Job not found.",
        )

    return job


@router.patch("/{job_id}/close", response_model=JobResponse)
async def close_job(
    job_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_recruiter),
):
    job = await job_service.close_job(
        db=db,
        job_id=job_id,
        organization_id=current_user.organization_id,
    )

    if job is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Job not found.",
        )

    return job
