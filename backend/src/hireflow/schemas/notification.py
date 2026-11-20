from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


class NotificationResponse(BaseModel):
    id: UUID
    title: str
    message: str
    notification_type: str
    reference_id: UUID | None
    is_read: bool
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class NotificationListResponse(BaseModel):
    items: list[NotificationResponse]
    total: int
    unread_count: int
    page: int
    page_size: int
    total_pages: int


class NotificationCreate(BaseModel):
    user_id: UUID
    title: str = Field(min_length=1, max_length=150)
    message: str = Field(min_length=1)
    notification_type: str = Field(min_length=1, max_length=50)
    reference_id: UUID | None = None
