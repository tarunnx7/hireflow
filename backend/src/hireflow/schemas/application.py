from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, model_validator

from hireflow.models.enums import ApplicationStatus


class ApplicationCreate(BaseModel):
    candidate_id: UUID
    job_id: UUID
    cover_letter: str | None = Field(default=None, max_length=10000)


class ApplicationUpdate(BaseModel):
    status: ApplicationStatus | None = None
    cover_letter: str | None = Field(default=None, max_length=10000)

    @model_validator(mode="after")
    def validate_update(self):
        if not self.model_fields_set:
            raise ValueError("At least one field must be provided.")

        if "status" in self.model_fields_set and self.status is None:
            raise ValueError("Status cannot be null.")

        return self


class ApplicationResponse(BaseModel):
    id: UUID
    candidate_id: UUID
    job_id: UUID
    status: ApplicationStatus
    cover_letter: str | None
    applied_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class ApplicationListResponse(BaseModel):
    items: list[ApplicationResponse]
    total: int
    page: int
    page_size: int
    total_pages: int
