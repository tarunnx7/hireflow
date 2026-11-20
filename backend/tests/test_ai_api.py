from types import SimpleNamespace
from uuid import uuid4

import pytest

from hireflow.api.routes import ai
from hireflow.core.authorization import require_recruitment_access
from hireflow.main import app


@pytest.fixture
def organization_id():
    return uuid4()


@pytest.fixture
def authenticated_client(client, organization_id):
    app.dependency_overrides[require_recruitment_access] = lambda: SimpleNamespace(
        id=uuid4(),
        organization_id=organization_id,
    )

    yield client

    app.dependency_overrides.pop(
        require_recruitment_access,
        None,
    )


@pytest.mark.asyncio
async def test_parse_resume_success(
    authenticated_client,
    organization_id,
    monkeypatch,
):
    candidate_id = uuid4()
    resume_id = uuid4()

    async def mock_get_resume_by_id(**kwargs):
        assert kwargs["candidate_id"] == candidate_id
        assert kwargs["resume_id"] == resume_id
        assert kwargs["organization_id"] == organization_id

        return SimpleNamespace(
            id=resume_id,
            storage_key="test-resume.pdf",
            extension=".pdf",
        )

    monkeypatch.setattr(
        ai,
        "get_resume_by_id",
        mock_get_resume_by_id,
    )

    monkeypatch.setattr(
        ai,
        "read_file",
        lambda storage_key: b"test resume content",
    )

    monkeypatch.setattr(
        ai,
        "parse_resume",
        lambda content, extension: {
            "personal_information": {
                "full_name": "John Smith",
                "email": "john@example.com",
                "phone": "+91 9876543210",
                "location": "Delhi, India",
            },
            "email": "john@example.com",
            "phone": "+91 9876543210",
            "skills": ["python", "fastapi"],
            "word_count": 150,
            "years_of_experience": 3.5,
            "professional_summary": "Backend developer.",
            "experience": [{"description": "Software Engineer at ABC."}],
            "education": [{"description": "Bachelor of Technology."}],
            "projects": [{"description": "Recruitment platform."}],
            "certifications": ["AWS Certified Developer"],
        },
    )

    response = await authenticated_client.get(
        f"/api/ai/candidates/{candidate_id}/resumes/{resume_id}/parse"
    )

    assert response.status_code == 200

    data = response.json()

    assert data["candidate_id"] == str(candidate_id)
    assert data["resume_id"] == str(resume_id)
    assert data["personal_information"]["full_name"] == "John Smith"
    assert data["email"] == "john@example.com"
    assert "python" in data["skills"]
    assert len(data["experience"]) == 1
    assert len(data["education"]) == 1
    assert len(data["projects"]) == 1
    assert len(data["certifications"]) == 1


@pytest.mark.asyncio
async def test_parse_resume_not_found(
    authenticated_client,
    monkeypatch,
):
    candidate_id = uuid4()
    resume_id = uuid4()

    async def mock_get_resume_by_id(**kwargs):
        return None

    monkeypatch.setattr(
        ai,
        "get_resume_by_id",
        mock_get_resume_by_id,
    )

    response = await authenticated_client.get(
        f"/api/ai/candidates/{candidate_id}/resumes/{resume_id}/parse"
    )

    assert response.status_code == 404


@pytest.mark.asyncio
async def test_parse_resume_extraction_failure(
    authenticated_client,
    monkeypatch,
):
    candidate_id = uuid4()
    resume_id = uuid4()

    async def mock_get_resume_by_id(**kwargs):
        return SimpleNamespace(
            id=resume_id,
            storage_key="invalid-resume.pdf",
            extension=".pdf",
        )

    monkeypatch.setattr(
        ai,
        "get_resume_by_id",
        mock_get_resume_by_id,
    )

    monkeypatch.setattr(
        ai,
        "read_file",
        lambda storage_key: b"invalid content",
    )

    def mock_parse_resume(content, extension):
        raise ValueError("No extractable text found in the resume.")

    monkeypatch.setattr(
        ai,
        "parse_resume",
        mock_parse_resume,
    )

    response = await authenticated_client.get(
        f"/api/ai/candidates/{candidate_id}/resumes/{resume_id}/parse"
    )

    assert response.status_code == 422


@pytest.mark.asyncio
async def test_job_matching_success(
    authenticated_client,
    organization_id,
    monkeypatch,
):
    job_id = uuid4()

    async def mock_match_candidates_to_job(**kwargs):
        assert kwargs["job_id"] == job_id
        assert kwargs["organization_id"] == organization_id
        assert kwargs["top_k"] == 5

        return {
            "job_id": str(job_id),
            "total_candidates": 1,
            "matches": [
                {
                    "candidate_id": str(uuid4()),
                    "candidate_name": "John Smith",
                    "score": 91.45,
                    "matched_skills": ["python", "fastapi"],
                    "missing_skills": ["docker"],
                    "matched_required_skills": ["python", "fastapi"],
                    "missing_required_skills": [],
                    "matched_preferred_skills": [],
                    "missing_preferred_skills": ["docker"],
                    "explanation": "Strong technical skill match.",
                    "score_breakdown": {
                        "required_skills": 90.0,
                        "preferred_skills": 80.0,
                        "technical_skills": 88.0,
                        "job_relevance": 95.0,
                        "experience_evidence": 100.0,
                    },
                }
            ],
        }

    monkeypatch.setattr(
        ai.job_matching_service,
        "match_candidates_to_job",
        mock_match_candidates_to_job,
    )

    response = await authenticated_client.post(
        f"/api/ai/jobs/{job_id}/match",
        json={"top_k": 5},
    )

    assert response.status_code == 200

    data = response.json()

    assert data["job_id"] == str(job_id)
    assert data["total_candidates"] == 1

    match = data["matches"][0]

    assert match["candidate_name"] == "John Smith"
    assert match["score"] == 91.45
    assert match["matched_required_skills"] == [
        "python",
        "fastapi",
    ]
    assert match["missing_preferred_skills"] == ["docker"]

    breakdown = match["score_breakdown"]

    assert breakdown["technical_skills"] == 88.0
    assert breakdown["required_skills"] == 90.0
    assert breakdown["preferred_skills"] == 80.0

    expected_score = round(
        breakdown["technical_skills"] * 0.65
        + breakdown["job_relevance"] * 0.15
        + breakdown["experience_evidence"] * 0.20,
        2,
    )

    assert match["score"] == expected_score


@pytest.mark.asyncio
async def test_job_matching_job_not_found(
    authenticated_client,
    monkeypatch,
):
    job_id = uuid4()

    async def mock_match_candidates_to_job(**kwargs):
        raise LookupError("Job not found.")

    monkeypatch.setattr(
        ai.job_matching_service,
        "match_candidates_to_job",
        mock_match_candidates_to_job,
    )

    response = await authenticated_client.post(
        f"/api/ai/jobs/{job_id}/match",
        json={"top_k": 10},
    )

    assert response.status_code == 404


@pytest.mark.asyncio
async def test_job_matching_rejects_closed_job(
    authenticated_client,
    monkeypatch,
):
    job_id = uuid4()

    async def mock_match_candidates_to_job(**kwargs):
        raise ValueError("Only open jobs can be matched.")

    monkeypatch.setattr(
        ai.job_matching_service,
        "match_candidates_to_job",
        mock_match_candidates_to_job,
    )

    response = await authenticated_client.post(
        f"/api/ai/jobs/{job_id}/match",
        json={"top_k": 10},
    )

    assert response.status_code == 409


@pytest.mark.asyncio
async def test_job_matching_validates_top_k(
    authenticated_client,
):
    job_id = uuid4()

    response = await authenticated_client.post(
        f"/api/ai/jobs/{job_id}/match",
        json={"top_k": 100},
    )

    assert response.status_code == 422
