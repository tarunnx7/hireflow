import pytest

from hireflow.core.security import create_access_token
from hireflow.models.enums import UserRole
from hireflow.models.organization import Organization
from hireflow.models.user import User


@pytest.fixture
def job_payload():
    return {
        "title": "Full Stack Developer",
        "description": "Develop and maintain web applications.",
        "location": "Remote",
        "employment_type": "full_time",
        "status": "open",
        "min_salary": 1200000,
        "max_salary": 1800000,
    }


@pytest.mark.asyncio
async def test_organization_cannot_access_another_organizations_job(
    client,
    test_db,
    job_payload,
):
    organization_a = Organization(
        name="Organization A",
        slug="organization-a",
    )
    organization_b = Organization(
        name="Organization B",
        slug="organization-b",
    )

    test_db.add_all([organization_a, organization_b])
    await test_db.flush()

    user_a = User(
        organization_id=organization_a.id,
        full_name="Recruiter A",
        email="recruiter-a@example.com",
        password_hash="test-password-hash",
        role=UserRole.ADMIN,
        is_active=True,
    )

    user_b = User(
        organization_id=organization_b.id,
        full_name="Recruiter B",
        email="recruiter-b@example.com",
        password_hash="test-password-hash",
        role=UserRole.ADMIN,
        is_active=True,
    )

    test_db.add_all([user_a, user_b])
    await test_db.commit()

    token_a = create_access_token(str(user_a.id))
    token_b = create_access_token(str(user_b.id))

    # Organization A creates a job.
    response = await client.post(
        "/api/v1/jobs/",
        json=job_payload,
        headers={"Authorization": f"Bearer {token_a}"},
    )

    assert response.status_code == 201

    job_id = response.json()["id"]

    # Organization A can see its own job in the listing.
    organization_a_jobs = await client.get(
        "/api/v1/jobs/",
        headers={"Authorization": f"Bearer {token_a}"},
    )

    assert organization_a_jobs.status_code == 200
    assert organization_a_jobs.json()["total"] == 1

    # Organization B cannot see Organization A's job.
    organization_b_jobs = await client.get(
        "/api/v1/jobs/",
        headers={"Authorization": f"Bearer {token_b}"},
    )

    assert organization_b_jobs.status_code == 200
    assert organization_b_jobs.json()["total"] == 0
    assert organization_b_jobs.json()["items"] == []

    # Organization A can retrieve its own job.
    own_job_response = await client.get(
        f"/api/v1/jobs/{job_id}",
        headers={"Authorization": f"Bearer {token_a}"},
    )

    assert own_job_response.status_code == 200

    # Organization B cannot retrieve Organization A's job.
    foreign_job_response = await client.get(
        f"/api/v1/jobs/{job_id}",
        headers={"Authorization": f"Bearer {token_b}"},
    )

    assert foreign_job_response.status_code == 404

    # Organization B cannot update Organization A's job.
    update_response = await client.patch(
        f"/api/v1/jobs/{job_id}",
        json={"title": "Unauthorized Update"},
        headers={"Authorization": f"Bearer {token_b}"},
    )

    assert update_response.status_code == 404

    # Organization B cannot close Organization A's job.
    close_response = await client.patch(
        f"/api/v1/jobs/{job_id}/close",
        headers={"Authorization": f"Bearer {token_b}"},
    )

    assert close_response.status_code == 404

    # Organization A's job remains unchanged.
    final_response = await client.get(
        f"/api/v1/jobs/{job_id}",
        headers={"Authorization": f"Bearer {token_a}"},
    )

    assert final_response.status_code == 200
    assert final_response.json()["title"] == "Full Stack Developer"
    assert final_response.json()["status"] == "open"

    @pytest.mark.asyncio
    async def test_jobs_endpoint_rejects_unauthenticated_requests(client):
        response = await client.get("/api/v1/jobs/")

        assert response.status_code == 401


@pytest.mark.asyncio
async def test_jobs_endpoint_rejects_invalid_token(client):
    response = await client.get(
        "/api/v1/jobs/",
        headers={"Authorization": "Bearer invalid-token"},
    )

    assert response.status_code == 401


@pytest.mark.asyncio
async def test_jobs_endpoint_rejects_unauthenticated_requests(client):
    response = await client.get("/api/v1/jobs/")

    assert response.status_code == 401
