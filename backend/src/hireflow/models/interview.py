import uuid
from datetime import datetime
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from hireflow.models.application import Application
from sqlalchemy import (
    CheckConstraint,
    DateTime,
    Enum,
    ForeignKey,
    Index,
    Integer,
    String,
    Text,
    Uuid,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from hireflow.core.database import Base
from hireflow.models.enums import InterviewStatus, InterviewType


class Interview(Base):
    __tablename__ = "interviews"

    __table_args__ = (
        Index(
            "ix_interviews_application_status",
            "application_id",
            "status",
        ),
        CheckConstraint(
            "duration_minutes > 0",
            name="ck_interviews_duration_positive",
        ),
    )

    id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
    )

    application_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("applications.id"),
        nullable=False,
    )

    interview_type: Mapped[InterviewType] = mapped_column(
        Enum(
            InterviewType,
            native_enum=False,
            values_callable=lambda enum: [item.value for item in enum],
            length=30,
        ),
        nullable=False,
    )

    status: Mapped[InterviewStatus] = mapped_column(
        Enum(
            InterviewStatus,
            native_enum=False,
            values_callable=lambda enum: [item.value for item in enum],
            length=30,
        ),
        default=InterviewStatus.SCHEDULED,
        nullable=False,
    )

    scheduled_at: Mapped[datetime] = mapped_column(
        DateTime,
        nullable=False,
    )

    duration_minutes: Mapped[int] = mapped_column(
        Integer,
        default=60,
        nullable=False,
    )

    meeting_url: Mapped[str | None] = mapped_column(
        String(500),
        nullable=True,
    )

    feedback: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime,
        server_default=func.now(),
        nullable=False,
    )

    application: Mapped["Application"] = relationship(
        back_populates="interviews",
    )
