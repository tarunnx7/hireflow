from uuid import uuid4

import pytest
from fastapi import HTTPException

from hireflow.core.authorization import (
    require_admin,
    require_hiring_manager,
    require_recruiter,
)
from hireflow.models.enums import UserRole
from hireflow.models.user import User


def create_test_user(role: UserRole) -> User:
    return User(
        id=uuid4(),
        organization_id=uuid4(),
        full_name="Test User",
        email="test@example.com",
        password_hash="test_hash",
        role=role,
        is_active=True,
    )


@pytest.mark.asyncio
async def test_admin_can_access_admin_routes():
    user = create_test_user(UserRole.ADMIN)

    result = await require_admin(current_user=user)

    assert result == user


@pytest.mark.asyncio
async def test_recruiter_cannot_access_admin_routes():
    user = create_test_user(UserRole.RECRUITER)

    with pytest.raises(HTTPException) as exc:
        await require_admin(current_user=user)

    assert exc.value.status_code == 403


@pytest.mark.asyncio
async def test_recruiter_can_access_recruitment_routes():
    user = create_test_user(UserRole.RECRUITER)

    result = await require_recruiter(current_user=user)

    assert result == user


@pytest.mark.asyncio
async def test_hiring_manager_cannot_access_admin_routes():
    user = create_test_user(UserRole.HIRING_MANAGER)

    with pytest.raises(HTTPException) as exc:
        await require_admin(current_user=user)

    assert exc.value.status_code == 403


@pytest.mark.asyncio
async def test_hiring_manager_can_access_hiring_manager_routes():
    user = create_test_user(UserRole.HIRING_MANAGER)

    result = await require_hiring_manager(current_user=user)

    assert result == user
