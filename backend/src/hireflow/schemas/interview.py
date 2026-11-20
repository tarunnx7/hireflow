from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, HttpUrl, model_validator

from hireflow.models.enums import InterviewStatus, InterviewType


class InterviewCreate(BaseModel):
    application_id: UUID
    interview_type: InterviewType
    scheduled_at: datetime
    duration_minutes: int = Field(default=60, ge=15, le=480)
    meeting_url: HttpUrl | None = None

    @model_validator(mode="after")
    def validate_schedule(self):
        if self.scheduled_at.tzinfo is None:
            raise ValueError("scheduled_at must include a timezone.")
        return self


class InterviewUpdate(BaseModel):
    interview_type: InterviewType | None = None
    scheduled_at: datetime | None = None
    duration_minutes: int | None = Field(default=None, ge=15, le=480)
    meeting_url: HttpUrl | None = None

    @model_validator(mode="after")
    def validate_update(self):
        if not self.model_fields_set:
            raise ValueError("At least one field must be provided.")

        if "interview_type" in self.model_fields_set and self.interview_type is None:
            raise ValueError("Interview type cannot be null.")

        if "scheduled_at" in self.model_fields_set and (
            self.scheduled_at is None or self.scheduled_at.tzinfo is None
        ):
            raise ValueError("scheduled_at must include a timezone.")

        if (
            "duration_minutes" in self.model_fields_set
            and self.duration_minutes is None
        ):
            raise ValueError("Duration cannot be null.")

        return self


class InterviewStatusUpdate(BaseModel):
    status: InterviewStatus


class InterviewFeedbackUpdate(BaseModel):
    feedback: str = Field(min_length=1, max_length=10000)


class InterviewResponse(BaseModel):
    id: UUID
    application_id: UUID
    interview_type: InterviewType
    status: InterviewStatus
    scheduled_at: datetime
    duration_minutes: int
    meeting_url: str | None
    feedback: str | None
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class InterviewListResponse(BaseModel):
    items: list[InterviewResponse]
    total: int
    page: int
    page_size: int
    total_pages: int
