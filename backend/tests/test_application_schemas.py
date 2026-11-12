import pytest
from pydantic import ValidationError

from hireflow.models.enums import ApplicationStatus
from hireflow.schemas.application import ApplicationCreate, ApplicationUpdate


def test_application_create_with_valid_data():
    payload = ApplicationCreate(
        candidate_id="11111111-1111-4111-8111-111111111111",
        job_id="22222222-2222-4222-8222-222222222222",
        cover_letter="I am interested in this position.",
    )

    assert payload.cover_letter == "I am interested in this position."


def test_application_create_without_cover_letter():
    payload = ApplicationCreate(
        candidate_id="11111111-1111-4111-8111-111111111111",
        job_id="22222222-2222-4222-8222-222222222222",
    )

    assert payload.cover_letter is None


def test_application_create_rejects_invalid_candidate_id():
    with pytest.raises(ValidationError):
        ApplicationCreate(
            candidate_id="invalid",
            job_id="22222222-2222-4222-8222-222222222222",
        )


def test_application_create_rejects_invalid_job_id():
    with pytest.raises(ValidationError):
        ApplicationCreate(
            candidate_id="11111111-1111-4111-8111-111111111111",
            job_id="invalid",
        )


def test_application_update_with_valid_status():
    payload = ApplicationUpdate(status=ApplicationStatus.SHORTLISTED)

    assert payload.status == ApplicationStatus.SHORTLISTED


def test_application_update_rejects_empty_payload():
    with pytest.raises(ValidationError):
        ApplicationUpdate()


def test_application_update_rejects_null_status():
    with pytest.raises(ValidationError):
        ApplicationUpdate(status=None)


def test_application_update_allows_cover_letter_to_be_cleared():
    payload = ApplicationUpdate(cover_letter=None)

    assert payload.cover_letter is None
