from uuid import UUID

from fastapi import HTTPException, UploadFile, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from hireflow.core import resume_storage
from hireflow.models.candidate import Candidate
from hireflow.models.resume import Resume
from hireflow.repositories import resume_repository


async def ensure_candidate_access(
    db: AsyncSession,
    candidate_id: UUID,
    organization_id: UUID,
) -> Candidate:
    candidate = await db.scalar(
        select(Candidate).where(
            Candidate.id == candidate_id,
            Candidate.organization_id == organization_id,
        )
    )

    if candidate is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Candidate not found.",
        )

    return candidate


async def upload_resume(
    db: AsyncSession,
    candidate_id: UUID,
    organization_id: UUID,
    upload: UploadFile,
) -> Resume:
    await ensure_candidate_access(
        db,
        candidate_id,
        organization_id,
    )

    (
        content,
        filename,
        extension,
        checksum,
    ) = await resume_storage.read_and_validate_upload(upload)

    storage_key = resume_storage.generate_storage_key(
        organization_id,
        candidate_id,
        extension,
    )

    file_saved = False

    try:
        resume = Resume(
            organization_id=organization_id,
            candidate_id=candidate_id,
            version=await resume_repository.get_next_version(
                db,
                organization_id,
                candidate_id,
            ),
            original_filename=filename,
            storage_key=storage_key,
            content_type=resume_storage.ALLOWED_CONTENT_TYPES[extension],
            file_extension=extension,
            file_size=len(content),
            checksum_sha256=checksum,
            is_current=True,
        )

        resume_storage.save_file(storage_key, content)
        file_saved = True

        await resume_repository.unset_current_resume(
            db,
            organization_id,
            candidate_id,
        )

        await resume_repository.create_resume(db, resume)

        await db.commit()
        await db.refresh(resume)

        return resume

    except Exception:
        await db.rollback()

        if file_saved:
            resume_storage.delete_file(storage_key)

        raise


async def get_resume_history(
    db: AsyncSession,
    candidate_id: UUID,
    organization_id: UUID,
) -> tuple[list[Resume], int]:
    await ensure_candidate_access(
        db,
        candidate_id,
        organization_id,
    )

    return await resume_repository.list_resumes(
        db,
        organization_id,
        candidate_id,
    )


async def get_resume_download(
    db: AsyncSession,
    candidate_id: UUID,
    organization_id: UUID,
    resume_id: UUID | None = None,
) -> tuple[Resume, bytes]:
    await ensure_candidate_access(
        db,
        candidate_id,
        organization_id,
    )

    if resume_id:
        resume = await resume_repository.get_resume_by_id(
            db,
            resume_id,
            organization_id,
            candidate_id,
        )
    else:
        resume = await resume_repository.get_current_resume(
            db,
            organization_id,
            candidate_id,
        )

    if resume is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Resume not found.",
        )

    try:
        content = resume_storage.read_file(resume.storage_key)

    except (FileNotFoundError, ValueError):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Resume file is unavailable.",
        ) from None

    return resume, content


async def delete_resume(
    db: AsyncSession,
    candidate_id: UUID,
    organization_id: UUID,
    resume_id: UUID,
) -> None:
    await ensure_candidate_access(
        db,
        candidate_id,
        organization_id,
    )

    resume = await resume_repository.get_resume_by_id(
        db,
        resume_id,
        organization_id,
        candidate_id,
    )

    if resume is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Resume not found.",
        )

    storage_key = resume.storage_key

    try:
        await resume_repository.delete_resume(db, resume)
        await db.commit()

    except Exception:
        await db.rollback()
        raise

    resume_storage.delete_file(storage_key)
