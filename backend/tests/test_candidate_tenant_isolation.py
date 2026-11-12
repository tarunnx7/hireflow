import pytest
import pytest_asyncio

from hireflow.core.security import create_access_token
from hireflow.models.enums import UserRole
from hireflow.models.organization import Organization
from hireflow.models.user import User


@pytest.fixture
def candidate_payload():
    return {
        "full_name": "Rahul Sharma",
        "email": "rahul.sharma@example.com",
        "phone": "+919876543210",
        "resume_url": "https://example.com/resume.pdf",
        "linkedin_url": "https://www.linkedin.com/in/rahul-sharma",
        "location": "Delhi, India",
        "summary": "Full Stack Developer with React and Python experience.",
    }


@pytest_asyncio.fixture
async def tenant_context(test_db):
    organization_a = Organization(
        name="Candidate Organization A",
        slug="candidate-organization-a",
    )

    organization_b = Organization(
        name="Candidate Organization B",
        slug="candidate-organization-b",
    )

    test_db.add_all([organization_a, organization_b])
    await test_db.flush()

    user_a = User(
        organization_id=organization_a.id,
        full_name="Recruiter A",
        email="candidate-recruiter-a@example.com",
        password_hash="test-password-hash",
        role=UserRole.ADMIN,
        is_active=True,
    )

    user_b = User(
        organization_id=organization_b.id,
        full_name="Recruiter B",
        email="candidate-recruiter-b@example.com",
        password_hash="test-password-hash",
        role=UserRole.ADMIN,
        is_active=True,
    )

    test_db.add_all([user_a, user_b])
    await test_db.commit()

    return {
        "organization_a": organization_a,
        "organization_b": organization_b,
        "user_a": user_a,
        "user_b": user_b,
        "token_a": create_access_token(str(user_a.id)),
        "token_b": create_access_token(str(user_b.id)),
    }


@pytest.mark.asyncio
async def test_candidate_crud_operations(
    client,
    candidate_payload,
    tenant_context,
):
    headers = {"Authorization": f"Bearer {tenant_context['token_a']}"}

    # Create candidate.
    create_response = await client.post(
        "/api/v1/candidates/",
        json=candidate_payload,
        headers=headers,
    )

    assert create_response.status_code == 201

    candidate = create_response.json()
    candidate_id = candidate["id"]

    assert candidate["full_name"] == "Rahul Sharma"

    # Retrieve candidate.
    get_response = await client.get(
        f"/api/v1/candidates/{candidate_id}",
        headers=headers,
    )

    assert get_response.status_code == 200
    assert get_response.json()["id"] == candidate_id

    # Update candidate.
    update_response = await client.patch(
        f"/api/v1/candidates/{candidate_id}",
        json={
            "location": "Gurugram, India",
            "summary": "Updated candidate profile.",
        },
        headers=headers,
    )

    assert update_response.status_code == 200
    assert update_response.json()["location"] == "Gurugram, India"

    # Delete candidate.
    delete_response = await client.delete(
        f"/api/v1/candidates/{candidate_id}",
        headers=headers,
    )

    assert delete_response.status_code == 204

    # Verify deletion.
    final_response = await client.get(
        f"/api/v1/candidates/{candidate_id}",
        headers=headers,
    )

    assert final_response.status_code == 404


@pytest.mark.asyncio
async def test_candidate_duplicate_email_rejected(
    client,
    candidate_payload,
    tenant_context,
):
    headers = {"Authorization": f"Bearer {tenant_context['token_a']}"}

    first_response = await client.post(
        "/api/v1/candidates/",
        json=candidate_payload,
        headers=headers,
    )

    assert first_response.status_code == 201

    duplicate_response = await client.post(
        "/api/v1/candidates/",
        json=candidate_payload,
        headers=headers,
    )

    assert duplicate_response.status_code == 409


@pytest.mark.asyncio
async def test_candidate_search_and_pagination(
    client,
    candidate_payload,
    tenant_context,
):
    headers = {"Authorization": f"Bearer {tenant_context['token_a']}"}

    await client.post(
        "/api/v1/candidates/",
        json=candidate_payload,
        headers=headers,
    )

    search_response = await client.get(
        "/api/v1/candidates/?search=Rahul",
        headers=headers,
    )

    assert search_response.status_code == 200
    assert search_response.json()["total"] == 1

    empty_response = await client.get(
        "/api/v1/candidates/?search=Nonexistent",
        headers=headers,
    )

    assert empty_response.status_code == 200
    assert empty_response.json()["total"] == 0
    assert empty_response.json()["items"] == []

    pagination_response = await client.get(
        "/api/v1/candidates/?page=1&page_size=10",
        headers=headers,
    )

    assert pagination_response.status_code == 200
    assert pagination_response.json()["page"] == 1
    assert pagination_response.json()["page_size"] == 10


@pytest.mark.asyncio
async def test_candidate_tenant_isolation(
    client,
    candidate_payload,
    tenant_context,
):
    headers_a = {"Authorization": f"Bearer {tenant_context['token_a']}"}

    headers_b = {"Authorization": f"Bearer {tenant_context['token_b']}"}

    # Organization A creates a candidate.
    create_response = await client.post(
        "/api/v1/candidates/",
        json=candidate_payload,
        headers=headers_a,
    )

    assert create_response.status_code == 201

    candidate_id = create_response.json()["id"]

    # Organization A can retrieve its candidate.
    own_response = await client.get(
        f"/api/v1/candidates/{candidate_id}",
        headers=headers_a,
    )

    assert own_response.status_code == 200

    # Organization B cannot retrieve it.
    foreign_response = await client.get(
        f"/api/v1/candidates/{candidate_id}",
        headers=headers_b,
    )

    assert foreign_response.status_code == 404

    # Organization B cannot update it.
    update_response = await client.patch(
        f"/api/v1/candidates/{candidate_id}",
        json={"full_name": "Unauthorized Update"},
        headers=headers_b,
    )

    assert update_response.status_code == 404

    # Organization B cannot delete it.
    delete_response = await client.delete(
        f"/api/v1/candidates/{candidate_id}",
        headers=headers_b,
    )

    assert delete_response.status_code == 404

    # Organization B cannot see it in the listing.
    list_response = await client.get(
        "/api/v1/candidates/",
        headers=headers_b,
    )

    assert list_response.status_code == 200
    assert list_response.json()["total"] == 0

    # Organization A's candidate remains unchanged.
    final_response = await client.get(
        f"/api/v1/candidates/{candidate_id}",
        headers=headers_a,
    )

    assert final_response.status_code == 200
    assert final_response.json()["full_name"] == "Rahul Sharma"


@pytest.mark.asyncio
async def test_candidates_endpoint_rejects_unauthenticated_requests(client):
    response = await client.get("/api/v1/candidates/")

    assert response.status_code == 401


@pytest.mark.asyncio
async def test_candidates_endpoint_rejects_invalid_token(client):
    response = await client.get(
        "/api/v1/candidates/",
        headers={"Authorization": "Bearer invalid-token"},
    )

    assert response.status_code == 401
