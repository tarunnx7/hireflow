from fastapi import APIRouter, Depends

from hireflow.core.dependencies import get_current_user
from hireflow.models.user import User
from hireflow.schemas.auth import UserResponse

router = APIRouter(prefix="/users", tags=["Users"])


@router.get("/me", response_model=UserResponse)
async def get_my_profile(
    current_user: User = Depends(get_current_user),
):
    return UserResponse(
        id=str(current_user.id),
        full_name=current_user.full_name,
        email=current_user.email,
        role=current_user.role.value,
        organization_id=str(current_user.organization_id),
    )
