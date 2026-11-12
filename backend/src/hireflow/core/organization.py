from fastapi import Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from hireflow.core.database import get_db
from hireflow.core.dependencies import get_current_user
from hireflow.models.organization import Organization
from hireflow.models.user import User


async def get_current_organization(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> Organization:
    organization = await db.scalar(
        select(Organization).where(Organization.id == current_user.organization_id)
    )

    if organization is None:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Organization not found.",
        )

    return organization
