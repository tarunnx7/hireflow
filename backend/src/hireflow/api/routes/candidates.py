from math import ceil
from typing import Annotated
from uuid import UUID

from fastapi import (
    APIRouter,
    Depends,
    File,
    HTTPException,
    Query,
    UploadFile,
    status,
)
from fastapi.responses import Response
from sqlalchemy.ext.asyncio import AsyncSession

from hireflow.core.authorization import (
    require_recruiter,
    require_recruitment_access,
)
from hireflow.core.database import get_db
from hireflow.models.user import User
from hireflow.schemas.candidate import (
    CandidateCreate,
    CandidateResponse,
    CandidateUpdate,
)
from hireflow.schemas.resume import (
    ResumeListResponse,
    ResumeResponse,
    ResumeUploadResponse,
)
from hireflow.services import candidate_service, resume_service

router = APIRouter(prefix="/candidates", tags=["Candidates"])


@router.post(
    "/",
    response_model=CandidateResponse,
    status_code=status.HTTP_201_CREATED,
)
async def create_candidate(
    candidate_data: CandidateCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_recruiter),
):
    try:
        return await candidate_service.create_candidate(
            db=db,
            candidate_data=candidate_data,
            organization_id=current_user.organization_id,
        )
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(exc),
        ) from exc


@router.get("/")
async def list_candidates(
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    search: str | None = Query(default=None, max_length=100),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_recruitment_access),
):
    candidates, total = await candidate_service.list_candidates(
        db=db,
        organization_id=current_user.organization_id,
        page=page,
        page_size=page_size,
        search=search,
    )

    return {
        "items": [
            CandidateResponse.model_validate(candidate) for candidate in candidates
        ],
        "total": total,
        "page": page,
        "page_size": page_size,
        "total_pages": ceil(total / page_size) if total else 0,
    }


@router.get("/{candidate_id}", response_model=CandidateResponse)
async def get_candidate(
    candidate_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_recruitment_access),
):
    candidate = await candidate_service.get_candidate(
        db=db,
        candidate_id=candidate_id,
        organization_id=current_user.organization_id,
    )

    if candidate is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Candidate not found.",
        )

    return candidate


@router.patch("/{candidate_id}", response_model=CandidateResponse)
async def update_candidate(
    candidate_id: UUID,
    candidate_data: CandidateUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_recruiter),
):
    try:
        candidate = await candidate_service.update_candidate(
            db=db,
            candidate_id=candidate_id,
            organization_id=current_user.organization_id,
            candidate_data=candidate_data,
        )
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(exc),
        ) from exc

    if candidate is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Candidate not found.",
        )

    return candidate


@router.delete(
    "/{candidate_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
async def delete_candidate(
    candidate_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_recruiter),
):
    deleted = await candidate_service.delete_candidate(
        db=db,
        candidate_id=candidate_id,
        organization_id=current_user.organization_id,
    )

    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Candidate not found.",
        )


@router.post(
    "/{candidate_id}/resume",
    response_model=ResumeUploadResponse,
    status_code=status.HTTP_201_CREATED,
)
async def upload_candidate_resume(
    candidate_id: UUID,
    file: Annotated[UploadFile, File()],
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_recruiter),
):
    resume = await resume_service.upload_resume(
        db=db,
        candidate_id=candidate_id,
        organization_id=current_user.organization_id,
        upload=file,
    )

    return {
        "message": "Resume uploaded successfully.",
        "resume": resume,
    }


@router.get(
    "/{candidate_id}/resume",
    response_model=ResumeResponse,
)
async def get_current_candidate_resume(
    candidate_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_recruitment_access),
):
    resume, _ = await resume_service.get_resume_download(
        db=db,
        candidate_id=candidate_id,
        organization_id=current_user.organization_id,
    )

    return resume


@router.get(
    "/{candidate_id}/resume/download",
)
async def download_candidate_resume(
    candidate_id: UUID,
    resume_id: UUID | None = Query(default=None),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_recruitment_access),
):
    resume, content = await resume_service.get_resume_download(
        db=db,
        candidate_id=candidate_id,
        organization_id=current_user.organization_id,
        resume_id=resume_id,
    )

    safe_filename = resume.original_filename.replace('"', "")

    return Response(
        content=content,
        media_type=resume.content_type,
        headers={
            "Content-Disposition": (f'attachment; filename="{safe_filename}"'),
            "X-Content-Type-Options": "nosniff",
        },
    )


@router.get(
    "/{candidate_id}/resumes",
    response_model=ResumeListResponse,
)
async def list_candidate_resumes(
    candidate_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_recruitment_access),
):
    resumes, total = await resume_service.get_resume_history(
        db=db,
        candidate_id=candidate_id,
        organization_id=current_user.organization_id,
    )

    return {
        "items": resumes,
        "total": total,
    }


@router.delete(
    "/{candidate_id}/resume/{resume_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
async def delete_candidate_resume(
    candidate_id: UUID,
    resume_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_recruiter),
):
    await resume_service.delete_resume(
        db=db,
        candidate_id=candidate_id,
        organization_id=current_user.organization_id,
        resume_id=resume_id,
    )
