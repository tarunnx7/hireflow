from datetime import datetime
from decimal import Decimal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, model_validator

from hireflow.models.enums import EmploymentType, JobStatus


class JobCreate(BaseModel):
    title: str = Field(min_length=3, max_length=150)
    description: str = Field(min_length=10)
    location: str | None = Field(default=None, max_length=150)
    employment_type: EmploymentType
    status: JobStatus = JobStatus.DRAFT
    min_salary: Decimal | None = Field(default=None, ge=0)
    max_salary: Decimal | None = Field(default=None, ge=0)

    @model_validator(mode="after")
    def validate_salary_range(self):
        if (
            self.min_salary is not None
            and self.max_salary is not None
            and self.min_salary > self.max_salary
        ):
            raise ValueError("Minimum salary cannot exceed maximum salary.")
        return self


class JobUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=3, max_length=150)
    description: str | None = Field(default=None, min_length=10)
    location: str | None = Field(default=None, max_length=150)
    employment_type: EmploymentType | None = None
    status: JobStatus | None = None
    min_salary: Decimal | None = Field(default=None, ge=0)
    max_salary: Decimal | None = Field(default=None, ge=0)

    @model_validator(mode="after")
    def validate_update(self):
        if not self.model_fields_set:
            raise ValueError("At least one field must be provided.")

        for field in ("title", "description", "employment_type", "status"):
            if field in self.model_fields_set and getattr(self, field) is None:
                raise ValueError(f"{field} cannot be null.")

        if (
            self.min_salary is not None
            and self.max_salary is not None
            and self.min_salary > self.max_salary
        ):
            raise ValueError("Minimum salary cannot exceed maximum salary.")

        return self


class JobResponse(BaseModel):
    id: UUID
    organization_id: UUID
    title: str
    description: str
    location: str | None
    employment_type: EmploymentType
    status: JobStatus
    min_salary: Decimal | None
    max_salary: Decimal | None
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class JobListResponse(BaseModel):
    items: list[JobResponse]
    total: int
    page: int
    page_size: int
    total_pages: int
