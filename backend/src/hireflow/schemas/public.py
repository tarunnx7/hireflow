from uuid import UUID

from pydantic import BaseModel, ConfigDict, EmailStr, Field


class PublicOrganizationResponse(BaseModel):
    name: str
    slug: str

    model_config = ConfigDict(from_attributes=True)


class PublicJobResponse(BaseModel):
    id: UUID
    title: str
    description: str
    location: str | None
    employment_type: str
    min_salary: float | None
    max_salary: float | None

    model_config = ConfigDict(from_attributes=True)


class PublicGlobalJobResponse(PublicJobResponse):
    organization_name: str
    organization_slug: str


class PublicJobListResponse(BaseModel):
    items: list[PublicJobResponse]
    total: int
    page: int
    page_size: int
    total_pages: int


class PublicGlobalJobListResponse(BaseModel):
    items: list[PublicGlobalJobResponse]
    total: int
    page: int
    page_size: int
    total_pages: int


class PublicApplicationRequest(BaseModel):
    full_name: str = Field(min_length=2, max_length=120)
    email: EmailStr
    phone: str | None = Field(default=None, max_length=25)
    linkedin_url: str | None = Field(default=None, max_length=500)
    cover_letter: str | None = Field(default=None, max_length=5000)


class PublicApplicationResponse(BaseModel):
    message: str
    application_id: str
