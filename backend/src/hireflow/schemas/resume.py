from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict


class ResumeResponse(BaseModel):
    id: UUID
    candidate_id: UUID
    version: int
    original_filename: str
    content_type: str
    file_extension: str
    file_size: int
    checksum_sha256: str
    is_current: bool
    uploaded_at: datetime

    model_config = ConfigDict(from_attributes=True)


class ResumeListResponse(BaseModel):
    items: list[ResumeResponse]
    total: int


class ResumeUploadResponse(BaseModel):
    message: str
    resume: ResumeResponse


class ResumeDeleteResponse(BaseModel):
    message: str
