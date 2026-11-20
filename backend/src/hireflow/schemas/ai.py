from pydantic import BaseModel, Field


class ResumeParsingResponse(BaseModel):
    candidate_id: str
    resume_id: str
    email: str | None = None
    phone: str | None = None
    skills: list[str]
    word_count: int
    years_of_experience: float | None = None
    personal_information: dict = Field(default_factory=dict)
    professional_summary: str | None = None
    experience: list[dict] = Field(default_factory=list)
    education: list[dict] = Field(default_factory=list)
    projects: list[dict] = Field(default_factory=list)
    certifications: list[str] = Field(default_factory=list)


class JobMatchRequest(BaseModel):
    top_k: int = Field(default=10, ge=1, le=50)


class JobMatchScoreBreakdown(BaseModel):
    required_skills: float
    preferred_skills: float
    technical_skills: float
    job_relevance: float
    experience_evidence: float


class JobMatchResult(BaseModel):
    candidate_id: str
    candidate_name: str
    score: float
    matched_skills: list[str]
    missing_skills: list[str]
    matched_required_skills: list[str] = Field(default_factory=list)
    missing_required_skills: list[str] = Field(default_factory=list)
    matched_preferred_skills: list[str] = Field(default_factory=list)
    missing_preferred_skills: list[str] = Field(default_factory=list)
    explanation: str
    score_breakdown: JobMatchScoreBreakdown


class JobMatchResponse(BaseModel):
    job_id: str
    total_candidates: int
    matches: list[JobMatchResult]
