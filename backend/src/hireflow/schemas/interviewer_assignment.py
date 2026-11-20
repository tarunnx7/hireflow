from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict


class InterviewerAssignmentCreate(BaseModel):
    user_ids: list[UUID]


class InterviewerAssignmentResponse(BaseModel):
    id: UUID
    interview_id: UUID
    user_id: UUID
    assigned_at: datetime

    model_config = ConfigDict(from_attributes=True)
