from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from hireflow.core.authorization import require_admin
from hireflow.core.database import get_db
from hireflow.models.user import User
from hireflow.repositories.team_repository import TeamRepository
from hireflow.schemas.team import (
    InvitationAccept,
    InvitationCreate,
    InvitationResponse,
    TeamMemberResponse,
    TeamMemberUpdate,
)
from hireflow.services.team_service import TeamService

router = APIRouter(
    prefix="/team",
    tags=["Team Management"],
)


def get_service(
    db: AsyncSession = Depends(get_db),
) -> TeamService:

    return TeamService(TeamRepository(db))


@router.get(
    "/",
    response_model=list[TeamMemberResponse],
)
async def list_team_members(
    admin: User = Depends(require_admin),
    service: TeamService = Depends(get_service),
):

    return await service.list_members(admin.organization_id)


@router.post(
    "/invitations",
    response_model=InvitationResponse,
    status_code=status.HTTP_201_CREATED,
)
async def invite_recruiter(
    payload: InvitationCreate,
    admin: User = Depends(require_admin),
    db: AsyncSession = Depends(get_db),
    service: TeamService = Depends(get_service),
):

    try:
        return await service.invite_recruiter(
            db=db,
            organization_id=admin.organization_id,
            admin=admin,
            email=str(payload.email),
        )

    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(exc),
        ) from exc


@router.patch(
    "/{member_id}",
    response_model=TeamMemberResponse,
)
async def update_team_member(
    member_id: UUID,
    payload: TeamMemberUpdate,
    admin: User = Depends(require_admin),
    service: TeamService = Depends(get_service),
):

    try:
        return await service.update_member_status(
            organization_id=admin.organization_id,
            admin=admin,
            member_id=member_id,
            is_active=payload.is_active,
        )

    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(exc),
        ) from exc


@router.post(
    "/accept-invitation",
    response_model=TeamMemberResponse,
)
async def accept_invitation(
    payload: InvitationAccept,
    db: AsyncSession = Depends(get_db),
    service: TeamService = Depends(get_service),
):

    try:
        return await service.accept_invitation(
            db=db,
            token=payload.token,
            full_name=payload.full_name,
            password=payload.password,
        )

    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc),
        ) from exc
