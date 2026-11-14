from uuid import UUID

from hireflow.repositories.organization_repository import (
    OrganizationRepository,
)
from hireflow.schemas.organization import (
    OrganizationResponse,
    OrganizationUpdate,
)


class OrganizationService:
    def __init__(self, repository: OrganizationRepository):
        self.repository = repository

    async def get_organization(
        self,
        organization_id: UUID,
    ) -> OrganizationResponse:

        organization = await self.repository.get_by_id(organization_id)

        if organization is None:
            raise ValueError("Organization not found.")

        return OrganizationResponse(
            id=str(organization.id),
            name=organization.name,
            slug=organization.slug,
            website=organization.website,
            description=organization.description,
            logo_url=organization.logo_url,
            location=organization.location,
        )

    async def update_organization(
        self,
        organization_id: UUID,
        payload: OrganizationUpdate,
    ) -> OrganizationResponse:

        organization = await self.repository.get_by_id(organization_id)

        if organization is None:
            raise ValueError("Organization not found.")

        values = payload.model_dump(
            exclude_unset=True,
            mode="json",
        )

        for field in ("website", "logo_url"):
            if field in values and values[field] is None:
                values[field] = None

        await self.repository.update(
            organization,
            values,
        )

        return OrganizationResponse(
            id=str(organization.id),
            name=organization.name,
            slug=organization.slug,
            website=organization.website,
            description=organization.description,
            logo_url=organization.logo_url,
            location=organization.location,
        )
