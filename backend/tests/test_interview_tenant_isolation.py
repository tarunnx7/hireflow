import pytest
import pytest_asyncio

from hireflow.core.security import create_access_token
from hireflow.models.application import Application
from hireflow.models.candidate import Candidate
from hireflow.models.enums import (
    ApplicationStatus,
    EmploymentType,
    JobStatus,
    UserRole,
)
from hireflow.models.job import Job
from hireflow.models.organization import Organization
from hireflow.models.user import User


@pytest_asyncio.fixture
async def interview_context(client, test_db):
    organization_a = Organization(name="Interview Org A", slug="interview-org-a")
    organization_b = Organization(name="Interview Org B", slug="interview-org-b")

    test_db.add_all([organization_a, organization_b])
    await test_db.flush()

    user_a = User(
        organization_id=organization_a.id,
        full_name="Admin A",
        email="interview-admin-a@example.com",
        password_hash="test-hash",
        role=UserRole.ADMIN,
        is_active=True,
    )
    user_b = User(
        organization_id=organization_b.id,
        full_name="Admin B",
        email="interview-admin-b@example.com",
        password_hash="test-hash",
        role=UserRole.ADMIN,
        is_active=True,
    )

    candidate = Candidate(
        organization_id=organization_a.id,
        full_name="Interview Candidate",
        email="interview-candidate@example.com",
    )

    job = Job(
        organization_id=organization_a.id,
        title="Backend Engineer",
        description="Backend engineering position.",
        employment_type=EmploymentType.FULL_TIME,
        status=JobStatus.OPEN,
    )

    test_db.add_all([user_a, user_b, candidate, job])
    await test_db.flush()

    application = Application(
        candidate_id=candidate.id,
        job_id=job.id,
        status=ApplicationStatus.SHORTLISTED,
    )

    test_db.add(application)
    await test_db.commit()

    return {
        "candidate": candidate,
        "job": job,
        "application": application,
        "token_a": create_access_token(str(user_a.id)),
        "token_b": create_access_token(str(user_b.id)),
    }


@pytest.mark.asyncio
async def test_schedule_interview(client, interview_context):
    context = interview_context

    response = await client.post(
        "/api/v1/interviews/",
        headers={"Authorization": f"Bearer {context['token_a']}"},
        json={
            "application_id": str(context["application"].id),
            "interview_type": "video",
            "scheduled_at": "2026-12-01T10:00:00+05:30",
            "duration_minutes": 60,
            "meeting_url": "https://example.com/meeting",
        },
    )

    assert response.status_code == 201
    assert response.json()["status"] == "scheduled"
    assert response.json()["duration_minutes"] == 60


@pytest.mark.asyncio
async def test_list_interviews(client, interview_context):
    context = interview_context
    headers = {"Authorization": f"Bearer {context['token_a']}"}

    await client.post(
        "/api/v1/interviews/",
        headers=headers,
        json={
            "application_id": str(context["application"].id),
            "interview_type": "technical",
            "scheduled_at": "2026-12-01T10:00:00+05:30",
        },
    )

    response = await client.get(
        "/api/v1/interviews/",
        headers=headers,
    )

    assert response.status_code == 200
    assert response.json()["total"] == 1


@pytest.mark.asyncio
async def test_interview_tenant_isolation(client, interview_context):
    context = interview_context

    create_response = await client.post(
        "/api/v1/interviews/",
        headers={"Authorization": f"Bearer {context['token_a']}"},
        json={
            "application_id": str(context["application"].id),
            "interview_type": "video",
            "scheduled_at": "2026-12-01T10:00:00+05:30",
        },
    )

    assert create_response.status_code == 201
    interview_id = create_response.json()["id"]

    headers_b = {"Authorization": f"Bearer {context['token_b']}"}

    detail_response = await client.get(
        f"/api/v1/interviews/{interview_id}",
        headers=headers_b,
    )

    list_response = await client.get(
        "/api/v1/interviews/",
        headers=headers_b,
    )

    assert detail_response.status_code == 404
    assert list_response.status_code == 200
    assert list_response.json()["total"] == 0


@pytest.mark.asyncio
async def test_cannot_schedule_for_rejected_application(
    client,
    interview_context,
    test_db,
):
    context = interview_context
    context["application"].status = ApplicationStatus.REJECTED
    await test_db.commit()

    response = await client.post(
        "/api/v1/interviews/",
        headers={"Authorization": f"Bearer {context['token_a']}"},
        json={
            "application_id": str(context["application"].id),
            "interview_type": "video",
            "scheduled_at": "2026-12-01T10:00:00+05:30",
        },
    )

    assert response.status_code == 409


@pytest.mark.asyncio
async def test_interviews_require_authentication(client):
    response = await client.get("/api/v1/interviews/")

    assert response.status_code == 401


@pytest.mark.asyncio
async def test_interviews_reject_invalid_token(client):
    response = await client.get(
        "/api/v1/interviews/",
        headers={"Authorization": "Bearer invalid-token"},
    )

    assert response.status_code == 401
