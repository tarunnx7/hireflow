from collections.abc import Callable

from fastapi import Depends, HTTPException, status

from hireflow.core.dependencies import get_current_user
from hireflow.models.enums import UserRole
from hireflow.models.user import User


def require_roles(*allowed_roles: UserRole) -> Callable:
    async def role_checker(
        current_user: User = Depends(get_current_user),
    ) -> User:
        if current_user.role not in allowed_roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You do not have permission to perform this action.",
            )

        return current_user

    return role_checker


require_admin = require_roles(UserRole.ADMIN)

require_recruiter = require_roles(
    UserRole.ADMIN,
    UserRole.RECRUITER,
)

require_hiring_manager = require_roles(
    UserRole.ADMIN,
    UserRole.HIRING_MANAGER,
)

require_recruitment_access = require_roles(
    UserRole.ADMIN,
    UserRole.RECRUITER,
    UserRole.HIRING_MANAGER,
)
