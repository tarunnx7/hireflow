from datetime import date

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from hireflow.core.authorization import require_recruitment_access
from hireflow.core.database import get_db
from hireflow.models.user import User
from hireflow.schemas.analytics import RecruitmentDashboardResponse
from hireflow.services import analytics_service

router = APIRouter(
    prefix="/analytics",
    tags=["Analytics"],
)


@router.get(
    "/dashboard",
    response_model=RecruitmentDashboardResponse,
)
async def get_dashboard(
    start_date: date | None = Query(default=None),
    end_date: date | None = Query(default=None),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_recruitment_access),
):
    try:
        return await analytics_service.get_dashboard(
            db=db,
            organization_id=current_user.organization_id,
            start_date=start_date,
            end_date=end_date,
        )

    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=str(exc),
        ) from exc
