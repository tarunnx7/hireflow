from uuid import UUID

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from hireflow.models.notification import Notification
from hireflow.schemas.notification import NotificationCreate


async def create_notification(
    db: AsyncSession,
    organization_id: UUID,
    notification_data: NotificationCreate,
) -> Notification:
    notification = Notification(
        organization_id=organization_id,
        **notification_data.model_dump(),
    )

    db.add(notification)
    await db.flush()
    await db.refresh(notification)

    return notification


async def get_notifications(
    db: AsyncSession,
    organization_id: UUID,
    user_id: UUID,
    page: int = 1,
    page_size: int = 20,
):
    filters = [
        Notification.organization_id == organization_id,
        Notification.user_id == user_id,
    ]

    total = await db.scalar(select(func.count(Notification.id)).where(*filters))

    unread_count = await db.scalar(
        select(func.count(Notification.id)).where(
            *filters,
            Notification.is_read.is_(False),
        )
    )

    result = await db.scalars(
        select(Notification)
        .where(*filters)
        .order_by(Notification.created_at.desc())
        .offset((page - 1) * page_size)
        .limit(page_size)
    )

    return list(result.all()), total or 0, unread_count or 0


async def get_notification_by_id(
    db: AsyncSession,
    notification_id: UUID,
    organization_id: UUID,
    user_id: UUID,
) -> Notification | None:
    return await db.scalar(
        select(Notification).where(
            Notification.id == notification_id,
            Notification.organization_id == organization_id,
            Notification.user_id == user_id,
        )
    )


async def mark_notification_read(
    notification: Notification,
) -> Notification:
    notification.is_read = True
    return notification


async def mark_all_notifications_read(
    db: AsyncSession,
    organization_id: UUID,
    user_id: UUID,
) -> None:
    from sqlalchemy import update

    await db.execute(
        update(Notification)
        .where(
            Notification.organization_id == organization_id,
            Notification.user_id == user_id,
            Notification.is_read.is_(False),
        )
        .values(is_read=True)
    )
