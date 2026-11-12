from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from hireflow.repositories import candidate_repository
from hireflow.schemas.candidate import CandidateCreate, CandidateUpdate


async def create_candidate(
    db: AsyncSession,
    candidate_data: CandidateCreate,
    organization_id: UUID,
):
    try:
        existing_candidate = await candidate_repository.get_candidate_by_email(
            db=db,
            email=str(candidate_data.email),
            organization_id=organization_id,
        )

        if existing_candidate:
            raise ValueError("A candidate with this email already exists.")

        candidate = await candidate_repository.create_candidate(
            db=db,
            candidate_data=candidate_data,
            organization_id=organization_id,
        )

        await db.commit()
        await db.refresh(candidate)

        return candidate

    except Exception:
        await db.rollback()
        raise


async def get_candidate(
    db: AsyncSession,
    candidate_id: UUID,
    organization_id: UUID,
):
    return await candidate_repository.get_candidate_by_id(
        db=db,
        candidate_id=candidate_id,
        organization_id=organization_id,
    )


async def list_candidates(
    db: AsyncSession,
    organization_id: UUID,
    page: int = 1,
    page_size: int = 20,
    search: str | None = None,
):
    if page < 1:
        raise ValueError("Page must be greater than or equal to 1.")

    if not 1 <= page_size <= 100:
        raise ValueError("Page size must be between 1 and 100.")

    return await candidate_repository.get_candidates(
        db=db,
        organization_id=organization_id,
        page=page,
        page_size=page_size,
        search=search,
    )


async def update_candidate(
    db: AsyncSession,
    candidate_id: UUID,
    organization_id: UUID,
    candidate_data: CandidateUpdate,
):
    try:
        candidate = await candidate_repository.get_candidate_by_id(
            db=db,
            candidate_id=candidate_id,
            organization_id=organization_id,
        )

        if candidate is None:
            return None

        update_data = candidate_data.model_dump(exclude_unset=True)

        if "email" in update_data:
            existing_candidate = await candidate_repository.get_candidate_by_email(
                db=db,
                email=str(update_data["email"]),
                organization_id=organization_id,
            )

            if existing_candidate and existing_candidate.id != candidate.id:
                raise ValueError("A candidate with this email already exists.")

        await candidate_repository.update_candidate(
            db=db,
            candidate=candidate,
            candidate_data=candidate_data,
        )

        await db.commit()
        await db.refresh(candidate)

        return candidate

    except Exception:
        await db.rollback()
        raise


async def delete_candidate(
    db: AsyncSession,
    candidate_id: UUID,
    organization_id: UUID,
) -> bool:
    try:
        candidate = await candidate_repository.get_candidate_by_id(
            db=db,
            candidate_id=candidate_id,
            organization_id=organization_id,
        )

        if candidate is None:
            return False

        await candidate_repository.delete_candidate(
            db=db,
            candidate=candidate,
        )

        await db.commit()

        return True

    except Exception:
        await db.rollback()
        raise
