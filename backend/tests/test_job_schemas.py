from decimal import Decimal

import pytest
from pydantic import ValidationError

from hireflow.models.enums import EmploymentType, JobStatus
from hireflow.schemas.job import JobCreate, JobUpdate


def test_valid_job_creation():
    job = JobCreate(
        title="Full Stack Developer",
        description="Develop and maintain web applications.",
        location="Remote",
        employment_type=EmploymentType.FULL_TIME,
        status=JobStatus.OPEN,
        min_salary=Decimal(1200000),
        max_salary=Decimal(1800000),
    )

    assert job.title == "Full Stack Developer"
    assert job.status == JobStatus.OPEN


def test_job_title_cannot_be_too_short():
    with pytest.raises(ValidationError):
        JobCreate(
            title="AB",
            description="Develop and maintain web applications.",
            employment_type=EmploymentType.FULL_TIME,
        )


def test_job_description_cannot_be_too_short():
    with pytest.raises(ValidationError):
        JobCreate(
            title="Full Stack Developer",
            description="Short",
            employment_type=EmploymentType.FULL_TIME,
        )


def test_minimum_salary_cannot_be_negative():
    with pytest.raises(ValidationError):
        JobCreate(
            title="Full Stack Developer",
            description="Develop and maintain web applications.",
            employment_type=EmploymentType.FULL_TIME,
            min_salary=Decimal(-1000),
        )


def test_minimum_salary_cannot_exceed_maximum_salary():
    with pytest.raises(ValidationError):
        JobCreate(
            title="Full Stack Developer",
            description="Develop and maintain web applications.",
            employment_type=EmploymentType.FULL_TIME,
            min_salary=Decimal(2000000),
            max_salary=Decimal(1000000),
        )


def test_job_update_accepts_partial_data():
    update = JobUpdate(title="Senior Full Stack Developer")

    data = update.model_dump(exclude_unset=True)

    assert data == {"title": "Senior Full Stack Developer"}


def test_job_update_rejects_negative_salary():
    with pytest.raises(ValidationError):
        JobUpdate(min_salary=Decimal(-5000))


def test_job_update_rejects_invalid_salary_range():
    with pytest.raises(ValidationError):
        JobUpdate(
            min_salary=Decimal(2000000),
            max_salary=Decimal(1000000),
        )

        def test_job_update_rejects_empty_payload():
            with pytest.raises(ValidationError):
                JobUpdate()


def test_job_update_rejects_null_title():
    with pytest.raises(ValidationError):
        JobUpdate(title=None)


def test_job_update_rejects_null_employment_type():
    with pytest.raises(ValidationError):
        JobUpdate(employment_type=None)


def test_job_update_allows_clearing_optional_location():
    update = JobUpdate(location=None)

    assert update.model_dump(exclude_unset=True) == {"location": None}


def test_job_update_allows_clearing_optional_salary():
    update = JobUpdate(min_salary=None)

    assert update.model_dump(exclude_unset=True) == {"min_salary": None}


def test_job_update_rejects_empty_payload():
    with pytest.raises(ValidationError):
        JobUpdate()
