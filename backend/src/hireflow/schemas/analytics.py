from datetime import date
from uuid import UUID

from pydantic import BaseModel


class MetricResponse(BaseModel):
    total: int
    change_percentage: float | None = None


class PipelineMetric(BaseModel):
    status: str
    count: int


class JobPerformance(BaseModel):
    job_id: UUID
    job_title: str
    total_applications: int
    hired: int
    rejected: int


class InterviewMetric(BaseModel):
    total: int
    scheduled: int
    completed: int
    cancelled: int


class RecruitmentDashboardResponse(BaseModel):
    total_jobs: int
    open_jobs: int
    total_candidates: int
    total_applications: int
    total_hired: int
    total_rejected: int
    hiring_rate: float
    pipeline: list[PipelineMetric]
    interviews: InterviewMetric
    top_jobs: list[JobPerformance]


class AnalyticsDateFilter(BaseModel):
    start_date: date | None = None
    end_date: date | None = None
