from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from hireflow.core.authorization import require_recruitment_access
from hireflow.core.database import get_db
from hireflow.core.resume_storage import read_file
from hireflow.models.user import User
from hireflow.repositories.resume_repository import get_resume_by_id
from hireflow.schemas.ai import (
    JobMatchRequest,
    JobMatchResponse,
    ResumeParsingResponse,
)
from hireflow.services import job_matching_service
from hireflow.services.resume_parser_service import parse_resume

router = APIRouter(prefix="/ai", tags=["AI Recruitment"])


@router.get(
    "/candidates/{candidate_id}/resumes/{resume_id}/parse",
    response_model=ResumeParsingResponse,
)
async def parse_candidate_resume(
    candidate_id: UUID,
    resume_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_recruitment_access),
):
    resume = await get_resume_by_id(
        db=db,
        resume_id=resume_id,
        candidate_id=candidate_id,
        organization_id=current_user.organization_id,
    )

    if resume is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Resume not found.",
        )

    try:
        content = read_file(resume.storage_key)
        parsed = parse_resume(content, resume.file_extension)

    except (OSError, ValueError) as exc:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            detail=str(exc),
        ) from exc

    return {
        "candidate_id": str(candidate_id),
        "resume_id": str(resume.id),
        "personal_information": parsed["personal_information"],
        "email": parsed["email"],
        "phone": parsed["phone"],
        "skills": parsed["skills"],
        "word_count": parsed["word_count"],
        "professional_summary": parsed["professional_summary"],
        "experience": parsed["experience"],
        "education": parsed["education"],
        "projects": parsed["projects"],
        "certifications": parsed["certifications"],
        "years_of_experience": parsed["years_of_experience"],
    }


@router.post(
    "/jobs/{job_id}/match",
    response_model=JobMatchResponse,
)
async def match_job_candidates(
    job_id: UUID,
    payload: JobMatchRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_recruitment_access),
):
    try:
        return await job_matching_service.match_candidates_to_job(
            db=db,
            job_id=job_id,
            organization_id=current_user.organization_id,
            top_k=payload.top_k,
        )

    except LookupError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(exc),
        ) from exc

    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(exc),
        ) from exc
