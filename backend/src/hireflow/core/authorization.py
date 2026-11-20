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


async def require_admin(
    current_user: User = Depends(get_current_user),
) -> User:
    if current_user.role != UserRole.ADMIN:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Administrator access required.",
        )

    return current_user


async def require_recruiter(
    current_user: User = Depends(get_current_user),
) -> User:
    if current_user.role not in (
        UserRole.ADMIN,
        UserRole.RECRUITER,
    ):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Recruitment access required.",
        )

    return current_user


async def require_hiring_manager(
    current_user: User = Depends(get_current_user),
) -> User:
    """
    Legacy compatibility for existing Hiring Manager records.
    This is not a primary role for new organization members.
    """
    if current_user.role not in (
        UserRole.ADMIN,
        UserRole.HIRING_MANAGER,
    ):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Hiring manager access required.",
        )

    return current_user


async def require_organization_access(
    current_user: User = Depends(get_current_user),
) -> User:
    if current_user.role not in (
        UserRole.ADMIN,
        UserRole.RECRUITER,
        UserRole.HIRING_MANAGER,
    ):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Organization access required.",
        )

    return current_user


async def require_recruitment_access(
    current_user: User = Depends(get_current_user),
) -> User:
    return await require_recruiter(current_user)
