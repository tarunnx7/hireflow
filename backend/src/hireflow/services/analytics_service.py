from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from hireflow.repositories import analytics_repository


async def get_dashboard(
    db: AsyncSession,
    organization_id: UUID,
    start_date=None,
    end_date=None,
):
    if start_date and end_date and start_date > end_date:
        raise ValueError("Start date cannot be after end date.")

    return await analytics_repository.get_dashboard_metrics(
        db=db,
        organization_id=organization_id,
        start_date=start_date,
        end_date=end_date,
    )
