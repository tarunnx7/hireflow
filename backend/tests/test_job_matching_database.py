from uuid import uuid4

import pytest

from hireflow.models.candidate import Candidate
from hireflow.models.enums import EmploymentType, JobStatus
from hireflow.models.job import Job
from hireflow.models.organization import Organization
from hireflow.models.resume import Resume
from hireflow.services import job_matching_service


def create_organization(name: str) -> Organization:
    return Organization(
        id=uuid4(),
        name=name,
        slug=f"{name.lower().replace(' ', '-')}-{uuid4().hex[:8]}",
    )


def create_job(
    organization_id,
    status=JobStatus.OPEN,
) -> Job:
    return Job(
        id=uuid4(),
        organization_id=organization_id,
        title="Python Backend Developer",
        description="Python FastAPI SQL Docker PostgreSQL",
        employment_type=EmploymentType.FULL_TIME,
        status=status,
    )


def create_candidate(
    organization_id,
    email: str,
) -> Candidate:
    return Candidate(
        id=uuid4(),
        organization_id=organization_id,
        full_name="John Smith",
        email=email,
    )


def create_resume(
    organization_id,
    candidate_id,
    storage_key: str,
    is_current: bool = True,
) -> Resume:
    return Resume(
        id=uuid4(),
        organization_id=organization_id,
        candidate_id=candidate_id,
        version=1,
        original_filename="resume.docx",
        storage_key=storage_key,
        content_type=(
            "application/vnd.openxmlformats-officedocument.wordprocessingml.document"
        ),
        file_extension=".docx",
        file_size=1024,
        checksum_sha256="a" * 64,
        is_current=is_current,
    )


def mock_resume_text(content, extension):
    return "Python FastAPI SQL Docker PostgreSQL WORK EXPERIENCE\nBackend Developer"


@pytest.mark.asyncio
async def test_job_matching_returns_organization_candidates(
    test_db,
    monkeypatch,
):
    organization = create_organization("Company One")
    other_organization = create_organization("Company Two")

    test_db.add_all([organization, other_organization])
    await test_db.flush()

    job = create_job(organization.id)

    candidate_one = create_candidate(
        organization.id,
        "john@example.com",
    )

    candidate_two = create_candidate(
        other_organization.id,
        "jane@example.com",
    )

    test_db.add_all([job, candidate_one, candidate_two])
    await test_db.flush()

    resume_one = create_resume(
        organization.id,
        candidate_one.id,
        "resume-one.docx",
    )

    resume_two = create_resume(
        other_organization.id,
        candidate_two.id,
        "resume-two.docx",
    )

    test_db.add_all([resume_one, resume_two])
    await test_db.commit()

    monkeypatch.setattr(
        job_matching_service,
        "read_file",
        lambda storage_key: b"mock resume content",
    )

    monkeypatch.setattr(
        job_matching_service,
        "extract_resume_text",
        mock_resume_text,
    )

    result = await job_matching_service.match_candidates_to_job(
        db=test_db,
        job_id=job.id,
        organization_id=organization.id,
    )

    assert result["total_candidates"] == 1
    assert len(result["matches"]) == 1

    assert result["matches"][0]["candidate_id"] == str(candidate_one.id)

    assert result["matches"][0]["candidate_name"] == candidate_one.full_name


@pytest.mark.asyncio
async def test_job_matching_rejects_other_organization_job(
    test_db,
):
    organization = create_organization("Company One")
    other_organization = create_organization("Company Two")

    test_db.add_all([organization, other_organization])
    await test_db.flush()

    other_job = create_job(other_organization.id)

    test_db.add(other_job)
    await test_db.commit()

    with pytest.raises(LookupError, match="Job not found"):
        await job_matching_service.match_candidates_to_job(
            db=test_db,
            job_id=other_job.id,
            organization_id=organization.id,
        )


@pytest.mark.asyncio
async def test_job_matching_rejects_closed_job(
    test_db,
):
    organization = create_organization("Company One")

    test_db.add(organization)
    await test_db.flush()

    job = create_job(
        organization.id,
        status=JobStatus.CLOSED,
    )

    test_db.add(job)
    await test_db.commit()

    with pytest.raises(ValueError, match="Only open jobs"):
        await job_matching_service.match_candidates_to_job(
            db=test_db,
            job_id=job.id,
            organization_id=organization.id,
        )


@pytest.mark.asyncio
async def test_job_matching_only_uses_current_resumes(
    test_db,
    monkeypatch,
):
    organization = create_organization("Company One")

    test_db.add(organization)
    await test_db.flush()

    job = create_job(organization.id)

    candidate = create_candidate(
        organization.id,
        "john@example.com",
    )

    test_db.add_all([job, candidate])
    await test_db.flush()

    old_resume = create_resume(
        organization.id,
        candidate.id,
        "old-resume.docx",
        is_current=False,
    )

    current_resume = create_resume(
        organization.id,
        candidate.id,
        "current-resume.docx",
        is_current=True,
    )

    test_db.add_all([old_resume, current_resume])
    await test_db.commit()

    accessed_storage_keys = []

    def mock_read_file(storage_key):
        accessed_storage_keys.append(storage_key)
        return b"mock resume content"

    monkeypatch.setattr(
        job_matching_service,
        "read_file",
        mock_read_file,
    )

    monkeypatch.setattr(
        job_matching_service,
        "extract_resume_text",
        mock_resume_text,
    )

    result = await job_matching_service.match_candidates_to_job(
        db=test_db,
        job_id=job.id,
        organization_id=organization.id,
    )

    assert result["total_candidates"] == 1
    assert len(result["matches"]) == 1

    assert accessed_storage_keys == [
        "current-resume.docx",
    ]


@pytest.mark.asyncio
async def test_job_matching_skips_unreadable_resume(
    test_db,
    monkeypatch,
):
    organization = create_organization("Company One")

    test_db.add(organization)
    await test_db.flush()

    job = create_job(organization.id)

    candidate = create_candidate(
        organization.id,
        "john@example.com",
    )

    test_db.add_all([job, candidate])
    await test_db.flush()

    resume = create_resume(
        organization.id,
        candidate.id,
        "broken-resume.docx",
    )

    test_db.add(resume)
    await test_db.commit()

    def mock_read_file(storage_key):
        raise OSError("File not found")

    monkeypatch.setattr(
        job_matching_service,
        "read_file",
        mock_read_file,
    )

    result = await job_matching_service.match_candidates_to_job(
        db=test_db,
        job_id=job.id,
        organization_id=organization.id,
    )

    assert result["total_candidates"] == 0
    assert result["matches"] == []
