from uuid import UUID

from sqlalchemy import func, select, update
from sqlalchemy.ext.asyncio import AsyncSession

from hireflow.models.resume import Resume


async def get_resume_by_id(
    db: AsyncSession,
    resume_id: UUID,
    organization_id: UUID,
    candidate_id: UUID,
) -> Resume | None:
    statement = select(Resume).where(
        Resume.id == resume_id,
        Resume.organization_id == organization_id,
        Resume.candidate_id == candidate_id,
    )

    return await db.scalar(statement)


async def get_current_resume(
    db: AsyncSession,
    organization_id: UUID,
    candidate_id: UUID,
) -> Resume | None:
    statement = select(Resume).where(
        Resume.organization_id == organization_id,
        Resume.candidate_id == candidate_id,
        Resume.is_current.is_(True),
    )

    return await db.scalar(statement)


async def list_resumes(
    db: AsyncSession,
    organization_id: UUID,
    candidate_id: UUID,
) -> tuple[list[Resume], int]:
    statement = (
        select(Resume)
        .where(
            Resume.organization_id == organization_id,
            Resume.candidate_id == candidate_id,
        )
        .order_by(Resume.version.desc())
    )

    count_statement = (
        select(func.count())
        .select_from(Resume)
        .where(
            Resume.organization_id == organization_id,
            Resume.candidate_id == candidate_id,
        )
    )

    total = await db.scalar(count_statement)
    result = await db.scalars(statement)

    return list(result.all()), total or 0


async def get_next_version(
    db: AsyncSession,
    organization_id: UUID,
    candidate_id: UUID,
) -> int:
    statement = select(func.max(Resume.version)).where(
        Resume.organization_id == organization_id,
        Resume.candidate_id == candidate_id,
    )

    current_version = await db.scalar(statement)

    return (current_version or 0) + 1


async def unset_current_resume(
    db: AsyncSession,
    organization_id: UUID,
    candidate_id: UUID,
) -> None:
    statement = (
        update(Resume)
        .where(
            Resume.organization_id == organization_id,
            Resume.candidate_id == candidate_id,
            Resume.is_current.is_(True),
        )
        .values(is_current=False)
    )

    await db.execute(statement)


async def create_resume(
    db: AsyncSession,
    resume: Resume,
) -> Resume:
    db.add(resume)

    await db.flush()
    await db.refresh(resume)

    return resume


async def delete_resume(
    db: AsyncSession,
    resume: Resume,
) -> None:
    await db.delete(resume)
    await db.flush()


async def delete_all_resumes(
    db: AsyncSession,
    organization_id: UUID,
    candidate_id: UUID,
) -> list[Resume]:
    result = await db.scalars(
        select(Resume).where(
            Resume.organization_id == organization_id,
            Resume.candidate_id == candidate_id,
        )
    )

    resumes = list(result.all())

    for resume in resumes:
        await db.delete(resume)

    await db.flush()

    return resumes
