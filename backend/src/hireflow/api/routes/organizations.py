from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from hireflow.core.authorization import require_admin
from hireflow.core.database import get_db
from hireflow.models.user import User
from hireflow.repositories.organization_repository import (
    OrganizationRepository,
)
from hireflow.schemas.organization import (
    OrganizationResponse,
    OrganizationUpdate,
)
from hireflow.services.organization_service import OrganizationService

router = APIRouter(
    prefix="/organizations",
    tags=["Organizations"],
)


def get_service(
    db: AsyncSession = Depends(get_db),
) -> OrganizationService:

    return OrganizationService(OrganizationRepository(db))


@router.get(
    "/me",
    response_model=OrganizationResponse,
)
async def get_my_organization(
    admin: User = Depends(require_admin),
    service: OrganizationService = Depends(get_service),
):

    try:
        return await service.get_organization(admin.organization_id)

    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(exc),
        ) from exc


@router.patch(
    "/me",
    response_model=OrganizationResponse,
)
async def update_my_organization(
    payload: OrganizationUpdate,
    admin: User = Depends(require_admin),
    service: OrganizationService = Depends(get_service),
):

    try:
        return await service.update_organization(
            admin.organization_id,
            payload,
        )

    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(exc),
        ) from exc
