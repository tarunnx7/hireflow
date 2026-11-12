import pytest
import pytest_asyncio

from hireflow.core.security import create_access_token
from hireflow.models.candidate import Candidate
from hireflow.models.enums import EmploymentType, JobStatus, UserRole
from hireflow.models.job import Job
from hireflow.models.organization import Organization
from hireflow.models.user import User


@pytest_asyncio.fixture
async def application_context(client, test_db):
    organization_a = Organization(name="Organization A", slug="organization-a")
    organization_b = Organization(name="Organization B", slug="organization-b")

    test_db.add_all([organization_a, organization_b])
    await test_db.flush()

    user_a = User(
        organization_id=organization_a.id,
        full_name="Admin A",
        email="admin-a@example.com",
        password_hash="test-hash",
        role=UserRole.ADMIN,
        is_active=True,
    )
    user_b = User(
        organization_id=organization_b.id,
        full_name="Admin B",
        email="admin-b@example.com",
        password_hash="test-hash",
        role=UserRole.ADMIN,
        is_active=True,
    )

    candidate = Candidate(
        organization_id=organization_a.id,
        full_name="Rahul Sharma",
        email="rahul@example.com",
    )

    job = Job(
        organization_id=organization_a.id,
        title="Software Engineer",
        description="A software engineering position.",
        employment_type=EmploymentType.FULL_TIME,
        status=JobStatus.OPEN,
    )

    test_db.add_all([user_a, user_b, candidate, job])
    await test_db.commit()

    return {
        "organization_a": organization_a,
        "organization_b": organization_b,
        "user_a": user_a,
        "user_b": user_b,
        "candidate": candidate,
        "job": job,
        "token_a": create_access_token(str(user_a.id)),
        "token_b": create_access_token(str(user_b.id)),
    }


@pytest.mark.asyncio
async def test_create_application(client, application_context):
    context = application_context

    response = await client.post(
        "/api/v1/applications/",
        headers={"Authorization": f"Bearer {context['token_a']}"},
        json={
            "candidate_id": str(context["candidate"].id),
            "job_id": str(context["job"].id),
            "cover_letter": "I am interested in this position.",
        },
    )

    assert response.status_code == 201

    data = response.json()
    assert data["candidate_id"] == str(context["candidate"].id)
    assert data["job_id"] == str(context["job"].id)
    assert data["status"] == "applied"


@pytest.mark.asyncio
async def test_duplicate_application_is_rejected(client, application_context):
    context = application_context
    headers = {"Authorization": f"Bearer {context['token_a']}"}

    payload = {
        "candidate_id": str(context["candidate"].id),
        "job_id": str(context["job"].id),
    }

    first_response = await client.post(
        "/api/v1/applications/",
        headers=headers,
        json=payload,
    )

    second_response = await client.post(
        "/api/v1/applications/",
        headers=headers,
        json=payload,
    )

    assert first_response.status_code == 201
    assert second_response.status_code == 409


@pytest.mark.asyncio
async def test_list_applications(client, application_context):
    context = application_context
    headers = {"Authorization": f"Bearer {context['token_a']}"}

    await client.post(
        "/api/v1/applications/",
        headers=headers,
        json={
            "candidate_id": str(context["candidate"].id),
            "job_id": str(context["job"].id),
        },
    )

    response = await client.get(
        "/api/v1/applications/",
        headers=headers,
    )

    assert response.status_code == 200

    data = response.json()
    assert data["total"] == 1
    assert len(data["items"]) == 1


@pytest.mark.asyncio
async def test_application_tenant_isolation(client, application_context):
    context = application_context

    create_response = await client.post(
        "/api/v1/applications/",
        headers={"Authorization": f"Bearer {context['token_a']}"},
        json={
            "candidate_id": str(context["candidate"].id),
            "job_id": str(context["job"].id),
        },
    )

    assert create_response.status_code == 201
    application_id = create_response.json()["id"]

    headers_b = {"Authorization": f"Bearer {context['token_b']}"}

    detail_response = await client.get(
        f"/api/v1/applications/{application_id}",
        headers=headers_b,
    )

    list_response = await client.get(
        "/api/v1/applications/",
        headers=headers_b,
    )

    update_response = await client.patch(
        f"/api/v1/applications/{application_id}",
        headers=headers_b,
        json={"status": "shortlisted"},
    )

    assert detail_response.status_code == 404
    assert list_response.status_code == 200
    assert list_response.json()["total"] == 0
    assert update_response.status_code == 404


@pytest.mark.asyncio
async def test_applications_require_authentication(client):
    response = await client.get("/api/v1/applications/")

    assert response.status_code == 401


@pytest.mark.asyncio
async def test_applications_reject_invalid_token(client):
    response = await client.get(
        "/api/v1/applications/",
        headers={"Authorization": "Bearer invalid-token"},
    )

    assert response.status_code == 401
