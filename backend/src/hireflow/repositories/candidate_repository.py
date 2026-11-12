from uuid import UUID

from sqlalchemy import func, or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from hireflow.models.candidate import Candidate
from hireflow.repositories.base import apply_organization_scope
from hireflow.schemas.candidate import CandidateCreate, CandidateUpdate


async def create_candidate(
    db: AsyncSession,
    candidate_data: CandidateCreate,
    organization_id: UUID,
) -> Candidate:
    candidate = Candidate(
        **candidate_data.model_dump(mode="json"),
        organization_id=organization_id,
    )

    db.add(candidate)
    await db.flush()
    await db.refresh(candidate)

    return candidate


async def get_candidate_by_id(
    db: AsyncSession,
    candidate_id: UUID,
    organization_id: UUID,
) -> Candidate | None:
    statement = apply_organization_scope(
        select(Candidate).where(Candidate.id == candidate_id),
        Candidate,
        organization_id,
    )

    return await db.scalar(statement)


async def get_candidate_by_email(
    db: AsyncSession,
    email: str,
    organization_id: UUID,
) -> Candidate | None:
    statement = apply_organization_scope(
        select(Candidate).where(Candidate.email == email),
        Candidate,
        organization_id,
    )

    return await db.scalar(statement)


async def get_candidates(
    db: AsyncSession,
    organization_id: UUID,
    page: int = 1,
    page_size: int = 20,
    search: str | None = None,
) -> tuple[list[Candidate], int]:
    statement = apply_organization_scope(
        select(Candidate),
        Candidate,
        organization_id,
    )

    count_statement = apply_organization_scope(
        select(func.count()).select_from(Candidate),
        Candidate,
        organization_id,
    )

    if search:
        search_term = f"%{search.strip()}%"

        search_filter = or_(
            Candidate.full_name.ilike(search_term),
            Candidate.email.ilike(search_term),
            Candidate.location.ilike(search_term),
        )

        statement = statement.where(search_filter)
        count_statement = count_statement.where(search_filter)

    total = await db.scalar(count_statement)

    statement = (
        statement.order_by(Candidate.created_at.desc())
        .offset((page - 1) * page_size)
        .limit(page_size)
    )

    result = await db.scalars(statement)

    return list(result.all()), total or 0


async def update_candidate(
    db: AsyncSession,
    candidate: Candidate,
    candidate_data: CandidateUpdate,
) -> Candidate:
    update_data = candidate_data.model_dump(
        exclude_unset=True,
        mode="json",
    )

    for field, value in update_data.items():
        setattr(candidate, field, value)

    await db.flush()
    await db.refresh(candidate)

    return candidate


async def delete_candidate(
    db: AsyncSession,
    candidate: Candidate,
) -> None:
    await db.delete(candidate)
    await db.flush()
