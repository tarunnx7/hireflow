from typing import Annotated
from uuid import UUID

from fastapi import (
    APIRouter,
    Depends,
    File,
    Form,
    HTTPException,
    Query,
    UploadFile,
    status,
)
from pydantic import EmailStr
from sqlalchemy.ext.asyncio import AsyncSession

from hireflow.core.database import get_db
from hireflow.repositories.public_repository import PublicRepository
from hireflow.schemas.public import (
    PublicApplicationRequest,
    PublicApplicationResponse,
    PublicGlobalJobListResponse,
    PublicGlobalJobResponse,
    PublicJobListResponse,
    PublicJobResponse,
    PublicOrganizationResponse,
)
from hireflow.services.public_service import PublicService

router = APIRouter(prefix="/public", tags=["Public Careers"])


def get_public_service(
    db: AsyncSession = Depends(get_db),
) -> PublicService:
    return PublicService(PublicRepository(db))


# --------------------------------------------------
# ORGANIZATION
# --------------------------------------------------


@router.get(
    "/organizations/{slug}",
    response_model=PublicOrganizationResponse,
)
async def get_public_organization(
    slug: str,
    service: PublicService = Depends(get_public_service),
):
    try:
        return await service.get_organization(slug)

    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(exc),
        ) from exc


# --------------------------------------------------
# GLOBAL PUBLIC JOBS
# --------------------------------------------------


@router.get(
    "/jobs",
    response_model=PublicGlobalJobListResponse,
)
async def list_all_public_jobs(
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    service: PublicService = Depends(get_public_service),
):
    return await service.list_all_public_jobs(
        page=page,
        page_size=page_size,
    )


@router.get(
    "/jobs/{job_id}",
    response_model=PublicGlobalJobResponse,
)
async def get_global_public_job(
    job_id: UUID,
    service: PublicService = Depends(get_public_service),
):
    try:
        return await service.get_global_public_job(job_id)

    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(exc),
        ) from exc


# --------------------------------------------------
# ORGANIZATION-SPECIFIC JOBS
# --------------------------------------------------


@router.get(
    "/organizations/{slug}/jobs",
    response_model=PublicJobListResponse,
)
async def list_public_jobs(
    slug: str,
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    service: PublicService = Depends(get_public_service),
):
    try:
        return await service.list_jobs(
            organization_slug=slug,
            page=page,
            page_size=page_size,
        )

    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(exc),
        ) from exc


@router.get(
    "/organizations/{slug}/jobs/{job_id}",
    response_model=PublicJobResponse,
)
async def get_public_job(
    slug: str,
    job_id: UUID,
    service: PublicService = Depends(get_public_service),
):
    try:
        return await service.get_job(
            organization_slug=slug,
            job_id=job_id,
        )

    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(exc),
        ) from exc


# --------------------------------------------------
# PUBLIC APPLICATION SUBMISSION
# --------------------------------------------------


@router.post(
    "/organizations/{slug}/jobs/{job_id}/applications",
    response_model=PublicApplicationResponse,
    status_code=status.HTTP_201_CREATED,
)
async def submit_public_application(
    slug: str,
    job_id: UUID,
    full_name: Annotated[str, Form(min_length=2, max_length=120)],
    email: Annotated[EmailStr, Form()],
    phone: Annotated[str | None, Form(max_length=25)] = None,
    linkedin_url: Annotated[str | None, Form(max_length=500)] = None,
    cover_letter: Annotated[str | None, Form(max_length=5000)] = None,
    resume: Annotated[UploadFile | None, File()] = None,
    db: AsyncSession = Depends(get_db),
    service: PublicService = Depends(get_public_service),
):
    application_data = PublicApplicationRequest(
        full_name=full_name,
        email=email,
        phone=phone,
        linkedin_url=linkedin_url,
        cover_letter=cover_letter,
    )

    try:
        application = await service.submit_application(
            db=db,
            organization_slug=slug,
            job_id=job_id,
            application_data=application_data,
            resume=resume,
        )

        return PublicApplicationResponse(
            message="Application submitted successfully.",
            application_id=str(application.id),
        )

    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(exc),
        ) from exc
