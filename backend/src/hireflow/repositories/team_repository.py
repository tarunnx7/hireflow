from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from hireflow.models.invitation import Invitation
from hireflow.models.user import User


class TeamRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def list_members(
        self,
        organization_id: UUID,
    ) -> list[User]:

        result = await self.session.scalars(
            select(User)
            .where(User.organization_id == organization_id)
            .order_by(User.created_at.desc())
        )

        return list(result.all())

    async def get_member(
        self,
        organization_id: UUID,
        user_id: UUID,
    ) -> User | None:

        return await self.session.scalar(
            select(User).where(
                User.id == user_id,
                User.organization_id == organization_id,
            )
        )

    async def get_member_by_email(
        self,
        organization_id: UUID,
        email: str,
    ) -> User | None:

        return await self.session.scalar(
            select(User).where(
                User.organization_id == organization_id,
                User.email == email,
            )
        )

    async def get_invitation(
        self,
        token_hash: str,
    ) -> Invitation | None:

        return await self.session.scalar(
            select(Invitation).where(Invitation.token_hash == token_hash)
        )

    async def get_pending_invitation(
        self,
        organization_id: UUID,
        email: str,
    ) -> Invitation | None:

        result = await self.session.scalars(
            select(Invitation).where(
                Invitation.organization_id == organization_id,
                Invitation.email == email,
                Invitation.accepted_at.is_(None),
                Invitation.revoked_at.is_(None),
            )
        )

        return result.first()
