import hashlib
import secrets
from datetime import UTC, datetime, timedelta
from uuid import UUID

from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from hireflow.core.security import hash_password
from hireflow.models.enums import UserRole
from hireflow.models.invitation import Invitation
from hireflow.models.user import User
from hireflow.repositories.team_repository import TeamRepository
from hireflow.schemas.team import (
    InvitationResponse,
    TeamMemberResponse,
)


def hash_invitation_token(token: str) -> str:
    return hashlib.sha256(token.encode("utf-8")).hexdigest()


class TeamService:
    def __init__(self, repository: TeamRepository):
        self.repository = repository

    async def list_members(
        self,
        organization_id: UUID,
    ) -> list[TeamMemberResponse]:

        members = await self.repository.list_members(organization_id)

        return [
            TeamMemberResponse(
                id=str(member.id),
                full_name=member.full_name,
                email=member.email,
                role=member.role,
                is_active=member.is_active,
                created_at=member.created_at,
            )
            for member in members
        ]

    async def invite_recruiter(
        self,
        db: AsyncSession,
        organization_id: UUID,
        admin: User,
        email: str,
    ) -> InvitationResponse:

        normalized_email = email.strip().lower()

        existing_member = await self.repository.get_member_by_email(
            organization_id,
            normalized_email,
        )

        if existing_member:
            raise ValueError("This person is already a member of the organization.")

        pending = await self.repository.get_pending_invitation(
            organization_id,
            normalized_email,
        )

        if pending and pending.expires_at.replace(tzinfo=UTC) > datetime.now(UTC):
            raise ValueError("An active invitation already exists for this email.")

        if pending:
            pending.revoked_at = datetime.now(UTC)

        raw_token = secrets.token_urlsafe(32)

        invitation = Invitation(
            organization_id=organization_id,
            email=normalized_email,
            role=UserRole.RECRUITER,
            token_hash=hash_invitation_token(raw_token),
            invited_by_id=admin.id,
            expires_at=datetime.now(UTC) + timedelta(days=3),
        )

        db.add(invitation)

        try:
            await db.commit()
            await db.refresh(invitation)

        except IntegrityError as exc:
            await db.rollback()
            raise ValueError("Unable to create invitation.") from exc

        return InvitationResponse(
            id=str(invitation.id),
            email=invitation.email,
            role=invitation.role.value,
            expires_at=invitation.expires_at,
            invitation_token=raw_token,
        )

    async def accept_invitation(
        self,
        db: AsyncSession,
        token: str,
        full_name: str,
        password: str,
    ) -> TeamMemberResponse:

        token_hash = hash_invitation_token(token)

        invitation = await self.repository.get_invitation(token_hash)

        if invitation is None:
            raise ValueError("Invalid invitation.")

        now = datetime.now(UTC)

        expires_at = invitation.expires_at

        if expires_at.tzinfo is None:
            expires_at = expires_at.replace(tzinfo=UTC)

        if invitation.accepted_at is not None:
            raise ValueError("Invitation has already been accepted.")

        if invitation.revoked_at is not None:
            raise ValueError("Invitation has been revoked.")

        if expires_at <= now:
            raise ValueError("Invitation has expired.")

        existing_user = await self.repository.get_member_by_email(
            invitation.organization_id,
            invitation.email,
        )

        if existing_user:
            raise ValueError("An account with this email already exists.")

        user = User(
            organization_id=invitation.organization_id,
            full_name=full_name.strip(),
            email=invitation.email,
            password_hash=hash_password(password),
            role=UserRole.RECRUITER,
            is_active=True,
        )

        invitation.accepted_at = now

        db.add(user)

        try:
            await db.commit()
            await db.refresh(user)

        except IntegrityError as exc:
            await db.rollback()
            raise ValueError("Unable to accept invitation.") from exc

        return TeamMemberResponse(
            id=str(user.id),
            full_name=user.full_name,
            email=user.email,
            role=user.role,
            is_active=user.is_active,
            created_at=user.created_at,
        )

    async def update_member_status(
        self,
        organization_id: UUID,
        admin: User,
        member_id: UUID,
        is_active: bool,
    ) -> TeamMemberResponse:

        member = await self.repository.get_member(
            organization_id,
            member_id,
        )

        if member is None:
            raise ValueError("Team member not found.")

        if member.id == admin.id:
            raise ValueError("You cannot deactivate your own account.")

        if member.role == UserRole.ADMIN:
            raise ValueError(
                "Organization administrators cannot be deactivated through this endpoint."
            )

        member.is_active = is_active

        await self.repository.session.commit()
        await self.repository.session.refresh(member)

        return TeamMemberResponse(
            id=str(member.id),
            full_name=member.full_name,
            email=member.email,
            role=member.role,
            is_active=member.is_active,
            created_at=member.created_at,
        )
