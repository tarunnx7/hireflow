import pytest
from pydantic import ValidationError

from hireflow.models.enums import InterviewStatus, InterviewType
from hireflow.schemas.interview import (
    InterviewCreate,
    InterviewFeedbackUpdate,
    InterviewStatusUpdate,
    InterviewUpdate,
)


def test_valid_interview_creation():
    payload = InterviewCreate(
        application_id="11111111-1111-4111-8111-111111111111",
        interview_type=InterviewType.VIDEO,
        scheduled_at="2026-12-01T10:00:00+05:30",
        duration_minutes=60,
    )

    assert payload.duration_minutes == 60


def test_interview_rejects_invalid_duration():
    with pytest.raises(ValidationError):
        InterviewCreate(
            application_id="11111111-1111-4111-8111-111111111111",
            interview_type=InterviewType.VIDEO,
            scheduled_at="2026-12-01T10:00:00+05:30",
            duration_minutes=5,
        )


def test_interview_rejects_timezone_naive_datetime():
    with pytest.raises(ValidationError):
        InterviewCreate(
            application_id="11111111-1111-4111-8111-111111111111",
            interview_type=InterviewType.VIDEO,
            scheduled_at="2026-12-01T10:00:00",
        )


def test_interview_update_rejects_empty_payload():
    with pytest.raises(ValidationError):
        InterviewUpdate()


def test_interview_update_rejects_null_duration():
    with pytest.raises(ValidationError):
        InterviewUpdate(duration_minutes=None)


def test_valid_status_update():
    payload = InterviewStatusUpdate(status=InterviewStatus.COMPLETED)

    assert payload.status == InterviewStatus.COMPLETED


def test_feedback_cannot_be_empty():
    with pytest.raises(ValidationError):
        InterviewFeedbackUpdate(feedback="")


def test_valid_feedback():
    payload = InterviewFeedbackUpdate(feedback="Strong technical knowledge.")

    assert payload.feedback == "Strong technical knowledge."
