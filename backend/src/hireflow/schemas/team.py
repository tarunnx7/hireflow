from datetime import datetime

from pydantic import BaseModel, ConfigDict, EmailStr, Field

from hireflow.models.enums import UserRole


class InvitationCreate(BaseModel):
    email: EmailStr


class InvitationResponse(BaseModel):
    id: str
    email: EmailStr
    role: str
    expires_at: datetime
    invitation_token: str | None = None


class InvitationAccept(BaseModel):
    token: str = Field(min_length=32, max_length=256)
    full_name: str = Field(min_length=2, max_length=120)
    password: str = Field(min_length=8, max_length=128)


class TeamMemberResponse(BaseModel):
    id: str
    full_name: str
    email: EmailStr
    role: UserRole
    is_active: bool
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class TeamMemberUpdate(BaseModel):
    is_active: bool
