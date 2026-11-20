from types import SimpleNamespace
from uuid import uuid4

import pytest

from hireflow.core.authorization import require_recruitment_access
from hireflow.main import app
from hireflow.models.candidate import Candidate
from hireflow.models.enums import EmploymentType, JobStatus
from hireflow.models.job import Job
from hireflow.models.organization import Organization
from hireflow.models.resume import Resume


@pytest.fixture
def authenticated_client(client):
    organization_id = uuid4()

    app.dependency_overrides[require_recruitment_access] = lambda: SimpleNamespace(
        id=uuid4(),
        organization_id=organization_id,
    )

    yield client, organization_id

    app.dependency_overrides.pop(
        require_recruitment_access,
        None,
    )


@pytest.mark.asyncio
async def test_cannot_parse_another_organizations_resume(
    test_db,
    authenticated_client,
):
    client, _ = authenticated_client

    other_organization = Organization(
        id=uuid4(),
        name="Other Company",
        slug=f"other-company-{uuid4().hex[:8]}",
    )

    test_db.add(other_organization)
    await test_db.flush()

    candidate = Candidate(
        id=uuid4(),
        organization_id=other_organization.id,
        full_name="John Smith",
        email="john@example.com",
    )

    test_db.add(candidate)
    await test_db.flush()

    resume = Resume(
        id=uuid4(),
        organization_id=other_organization.id,
        candidate_id=candidate.id,
        version=1,
        original_filename="resume.docx",
        storage_key=f"resume-{uuid4().hex}.docx",
        content_type=(
            "application/vnd.openxmlformats-officedocument.wordprocessingml.document"
        ),
        file_extension=".docx",
        file_size=1024,
        checksum_sha256="a" * 64,
        is_current=True,
    )

    test_db.add(resume)
    await test_db.commit()

    response = await client.get(
        f"/api/ai/candidates/{candidate.id}/resumes/{resume.id}/parse"
    )

    assert response.status_code == 404


@pytest.mark.asyncio
async def test_cannot_match_another_organizations_job(
    test_db,
    authenticated_client,
):
    client, _ = authenticated_client

    other_organization = Organization(
        id=uuid4(),
        name="Other Company",
        slug=f"other-company-{uuid4().hex[:8]}",
    )

    test_db.add(other_organization)
    await test_db.flush()

    job = Job(
        id=uuid4(),
        organization_id=other_organization.id,
        title="Python Backend Developer",
        description="Python FastAPI SQL Docker",
        employment_type=EmploymentType.FULL_TIME,
        status=JobStatus.OPEN,
    )

    test_db.add(job)
    await test_db.commit()

    response = await client.post(
        f"/api/ai/jobs/{job.id}/match",
        json={"top_k": 10},
    )

    assert response.status_code == 404
