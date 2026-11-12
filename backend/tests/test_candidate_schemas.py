import pytest
from pydantic import ValidationError

from hireflow.schemas.candidate import CandidateCreate, CandidateUpdate


def test_valid_candidate_creation():
    candidate = CandidateCreate(
        full_name="Rahul Sharma",
        email="rahul.sharma@example.com",
        phone="+919876543210",
        location="Delhi, India",
    )

    assert candidate.full_name == "Rahul Sharma"
    assert str(candidate.email) == "rahul.sharma@example.com"


def test_candidate_requires_valid_email():
    with pytest.raises(ValidationError):
        CandidateCreate(
            full_name="Rahul Sharma",
            email="invalid-email",
        )


def test_candidate_requires_full_name():
    with pytest.raises(ValidationError):
        CandidateCreate(
            full_name="R",
            email="rahul.sharma@example.com",
        )


def test_candidate_rejects_invalid_resume_url():
    with pytest.raises(ValidationError):
        CandidateCreate(
            full_name="Rahul Sharma",
            email="rahul.sharma@example.com",
            resume_url="not-a-valid-url",
        )


def test_candidate_update_accepts_partial_data():
    update = CandidateUpdate(location="Gurugram, India")

    assert update.model_dump(exclude_unset=True) == {"location": "Gurugram, India"}


def test_candidate_update_rejects_empty_payload():
    with pytest.raises(ValidationError):
        CandidateUpdate()


def test_candidate_update_rejects_null_name():
    with pytest.raises(ValidationError):
        CandidateUpdate(full_name=None)


def test_candidate_update_allows_clearing_optional_fields():
    update = CandidateUpdate(phone=None)

    assert update.model_dump(exclude_unset=True) == {"phone": None}
