from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from hireflow.repositories import notification_repository
from hireflow.schemas.notification import NotificationCreate


async def create_notification(
    db: AsyncSession,
    organization_id: UUID,
    notification_data: NotificationCreate,
):
    notification = await notification_repository.create_notification(
        db,
        organization_id,
        notification_data,
    )

    return notification


async def list_notifications(
    db: AsyncSession,
    organization_id: UUID,
    user_id: UUID,
    page: int = 1,
    page_size: int = 20,
):
    if page < 1 or not 1 <= page_size <= 100:
        raise ValueError("Invalid pagination parameters.")

    return await notification_repository.get_notifications(
        db,
        organization_id,
        user_id,
        page,
        page_size,
    )


async def mark_as_read(
    db: AsyncSession,
    notification_id: UUID,
    organization_id: UUID,
    user_id: UUID,
):
    notification = await notification_repository.get_notification_by_id(
        db,
        notification_id,
        organization_id,
        user_id,
    )

    if notification is None:
        return None

    try:
        await notification_repository.mark_notification_read(notification)
        await db.commit()
        await db.refresh(notification)
        return notification

    except Exception:
        await db.rollback()
        raise


async def mark_all_as_read(
    db: AsyncSession,
    organization_id: UUID,
    user_id: UUID,
):
    try:
        await notification_repository.mark_all_notifications_read(
            db,
            organization_id,
            user_id,
        )
        await db.commit()

    except Exception:
        await db.rollback()
        raise
