from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from hireflow.core.database import get_db
from hireflow.core.security import (
    create_access_token,
    create_refresh_token,
    decode_token,
)
from hireflow.schemas.auth import (
    LoginRequest,
    RefreshTokenRequest,
    RegisterRequest,
    TokenResponse,
    UserResponse,
)
from hireflow.services.auth_service import (
    authenticate_user,
    register_organization_admin,
)

router = APIRouter(
    prefix="/auth",
    tags=["Authentication"],
)


def build_token_response(user) -> TokenResponse:

    user_data = UserResponse(
        id=str(user.id),
        full_name=user.full_name,
        email=user.email,
        role=user.role.value,
        organization_id=str(user.organization_id),
    )

    return TokenResponse(
        access_token=create_access_token(str(user.id)),
        refresh_token=create_refresh_token(str(user.id)),
        user=user_data,
    )


@router.post(
    "/register",
    response_model=TokenResponse,
    status_code=status.HTTP_201_CREATED,
)
async def register(
    payload: RegisterRequest,
    db: AsyncSession = Depends(get_db),
):

    try:
        user = await register_organization_admin(
            db=db,
            organization_name=payload.organization_name,
            full_name=payload.full_name,
            email=str(payload.email),
            password=payload.password,
        )

    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(exc),
        ) from exc

    return build_token_response(user)


@router.post(
    "/login",
    response_model=TokenResponse,
)
async def login(
    payload: LoginRequest,
    db: AsyncSession = Depends(get_db),
):

    user = await authenticate_user(
        db=db,
        email=str(payload.email),
        password=payload.password,
    )

    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password.",
            headers={
                "WWW-Authenticate": "Bearer",
            },
        )

    return build_token_response(user)


@router.post("/refresh")
async def refresh_token(
    payload: RefreshTokenRequest,
):

    user_id = decode_token(
        payload.refresh_token,
        expected_type="refresh",
    )

    if user_id is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired refresh token.",
        )

    return {
        "access_token": create_access_token(user_id),
        "token_type": "bearer",
    }
