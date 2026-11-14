from pydantic import BaseModel, ConfigDict, Field, HttpUrl


class OrganizationUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=2, max_length=120)
    website: HttpUrl | None = None
    description: str | None = Field(default=None, max_length=2000)
    logo_url: HttpUrl | None = None
    location: str | None = Field(default=None, max_length=150)


class OrganizationResponse(BaseModel):
    id: str
    name: str
    slug: str
    website: str | None
    description: str | None
    logo_url: str | None
    location: str | None

    model_config = ConfigDict(from_attributes=True)
