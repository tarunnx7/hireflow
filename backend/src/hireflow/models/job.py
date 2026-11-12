import uuid
from datetime import datetime
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from hireflow.models.application import Application
    from hireflow.models.organization import Organization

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
from hireflow.models.enums import EmploymentType, JobStatus


class Job(Base):
    __tablename__ = "jobs"

    __table_args__ = (
        Index(
            "ix_jobs_organization_status",
            "organization_id",
            "status",
        ),
        CheckConstraint(
            "min_salary IS NULL OR min_salary >= 0",
            name="ck_jobs_min_salary_nonnegative",
        ),
        CheckConstraint(
            "max_salary IS NULL OR max_salary >= 0",
            name="ck_jobs_max_salary_nonnegative",
        ),
        CheckConstraint(
            "min_salary IS NULL OR max_salary IS NULL OR min_salary <= max_salary",
            name="ck_jobs_salary_range",
        ),
    )

    id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
    )

    organization_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("organizations.id"),
        nullable=False,
    )

    title: Mapped[str] = mapped_column(
        String(150),
        nullable=False,
    )

    description: Mapped[str] = mapped_column(
        Text,
        nullable=False,
    )

    location: Mapped[str | None] = mapped_column(
        String(150),
        nullable=True,
    )

    employment_type: Mapped[EmploymentType] = mapped_column(
        Enum(
            EmploymentType,
            native_enum=False,
            values_callable=lambda enum: [item.value for item in enum],
            length=30,
        ),
        nullable=False,
    )

    status: Mapped[JobStatus] = mapped_column(
        Enum(
            JobStatus,
            native_enum=False,
            values_callable=lambda enum: [item.value for item in enum],
            length=30,
        ),
        default=JobStatus.DRAFT,
        nullable=False,
    )

    min_salary: Mapped[int | None] = mapped_column(
        Integer,
        nullable=True,
    )

    max_salary: Mapped[int | None] = mapped_column(
        Integer,
        nullable=True,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime,
        server_default=func.now(),
        nullable=False,
    )

    updated_at: Mapped[datetime] = mapped_column(
        DateTime,
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
    )

    organization: Mapped["Organization"] = relationship(
        back_populates="jobs",
    )

    applications: Mapped[list["Application"]] = relationship(
        back_populates="job",
    )
