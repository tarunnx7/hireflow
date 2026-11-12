from datetime import datetime
from uuid import UUID

from pydantic import (
    BaseModel,
    ConfigDict,
    EmailStr,
    Field,
    HttpUrl,
    model_validator,
)


class CandidateCreate(BaseModel):
    full_name: str = Field(min_length=2, max_length=120)
    email: EmailStr
    phone: str | None = Field(default=None, max_length=25)
    resume_url: HttpUrl | None = None
    linkedin_url: HttpUrl | None = None
    location: str | None = Field(default=None, max_length=150)
    summary: str | None = None


class CandidateUpdate(BaseModel):
    full_name: str | None = Field(default=None, min_length=2, max_length=120)
    email: EmailStr | None = None
    phone: str | None = Field(default=None, max_length=25)
    resume_url: HttpUrl | None = None
    linkedin_url: HttpUrl | None = None
    location: str | None = Field(default=None, max_length=150)
    summary: str | None = None

    @model_validator(mode="after")
    def validate_update(self):
        if not self.model_fields_set:
            raise ValueError("At least one field must be provided.")

        required_fields = ("full_name", "email")

        for field in required_fields:
            if field in self.model_fields_set and getattr(self, field) is None:
                raise ValueError(f"{field} cannot be null.")

        return self


class CandidateResponse(BaseModel):
    id: UUID
    organization_id: UUID
    full_name: str
    email: EmailStr
    phone: str | None
    resume_url: str | None
    linkedin_url: str | None
    location: str | None
    summary: str | None
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)
