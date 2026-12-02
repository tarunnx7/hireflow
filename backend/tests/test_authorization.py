from uuid import uuid4

import pytest
from fastapi import HTTPException

from hireflow.core.authorization import require_admin, require_member, require_recruiter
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
    assert await require_admin(current_user=user) == user


@pytest.mark.asyncio
async def test_member_cannot_access_admin_routes():
    user = create_test_user(UserRole.MEMBER)
    with pytest.raises(HTTPException) as exc:
        await require_admin(current_user=user)
    assert exc.value.status_code == 403


@pytest.mark.asyncio
async def test_member_can_access_organization_and_recruitment_routes():
    user = create_test_user(UserRole.MEMBER)
    assert await require_member(current_user=user) == user
    assert await require_recruiter(current_user=user) == user


@pytest.mark.asyncio
async def test_admin_can_access_member_routes():
    user = create_test_user(UserRole.ADMIN)
    assert await require_member(current_user=user) == user
