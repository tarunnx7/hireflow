from uuid import uuid4

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from hireflow.core.security import hash_password, verify_password
from hireflow.models.enums import UserRole
from hireflow.models.organization import Organization
from hireflow.models.user import User


def normalize_email(email: str) -> str:
    return email.strip().lower()


def generate_organization_slug(name: str) -> str:
    normalized = "-".join(name.lower().split())

    slug = "".join(
        character if character.isalnum() or character == "-" else "-"
        for character in normalized
    )

    slug = "-".join(part for part in slug.split("-") if part)

    return f"{slug}-{uuid4().hex[:8]}"


async def register_organization_admin(
    db: AsyncSession,
    organization_name: str,
    full_name: str,
    email: str,
    password: str,
) -> User:

    normalized_email = normalize_email(email)

    existing_user = await db.scalar(select(User).where(User.email == normalized_email))

    if existing_user:
        raise ValueError("An account with this email already exists.")

    organization = Organization(
        name=organization_name.strip(),
        slug=generate_organization_slug(organization_name),
    )

    db.add(organization)

    try:
        await db.flush()

        user = User(
            organization_id=organization.id,
            full_name=full_name.strip(),
            email=normalized_email,
            password_hash=hash_password(password),
            role=UserRole.ADMIN,
            is_active=True,
        )

        db.add(user)

        await db.commit()
        await db.refresh(user)

        return user

    except IntegrityError as exc:
        await db.rollback()
        raise ValueError(
            "An account with this email or organization already exists."
        ) from exc

    except Exception:
        await db.rollback()
        raise


async def authenticate_user(
    db: AsyncSession,
    email: str,
    password: str,
) -> User | None:

    normalized_email = normalize_email(email)

    user = await db.scalar(select(User).where(User.email == normalized_email))

    if user is None:
        return None

    if not user.is_active:
        return None

    if not verify_password(password, user.password_hash):
        return None

    return user
