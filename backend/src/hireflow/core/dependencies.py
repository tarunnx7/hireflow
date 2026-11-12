from uuid import UUID

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from hireflow.core.database import get_db
from hireflow.core.security import decode_token
from hireflow.models.user import User

bearer_scheme = HTTPBearer(auto_error=False)


async def get_current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
    db: AsyncSession = Depends(get_db),
) -> User:
    unauthorized = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Invalid or expired authentication credentials.",
        headers={"WWW-Authenticate": "Bearer"},
    )

    if credentials is None:
        raise unauthorized

    user_id = decode_token(
        credentials.credentials,
        expected_type="access",
    )

    if user_id is None:
        raise unauthorized

    try:
        parsed_user_id = UUID(user_id)
    except ValueError:
        raise unauthorized

    user = await db.scalar(select(User).where(User.id == parsed_user_id))

    if user is None or not user.is_active:
        raise unauthorized

    return user
