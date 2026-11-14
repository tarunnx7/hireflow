from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from hireflow.models.organization import Organization


class OrganizationRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def get_by_id(
        self,
        organization_id: UUID,
    ) -> Organization | None:

        return await self.session.scalar(
            select(Organization).where(Organization.id == organization_id)
        )

    async def update(
        self,
        organization: Organization,
        values: dict,
    ) -> Organization:

        for field, value in values.items():
            setattr(organization, field, value)

        await self.session.flush()

        return organization
