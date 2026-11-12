from uuid import uuid4

import pytest
from sqlalchemy import select

from hireflow.models.candidate import Candidate
from hireflow.models.job import Job
from hireflow.repositories.base import apply_organization_scope


def assert_organization_scope(statement, organization_id):
    compiled = statement.compile()

    assert "organization_id" in str(compiled)

    # SQLAlchemy keeps UUID values as bound parameters.
    assert organization_id in compiled.params.values()


def test_job_query_is_scoped_to_organization():
    organization_a = uuid4()
    organization_b = uuid4()

    statement = apply_organization_scope(
        select(Job),
        Job,
        organization_a,
    )

    assert_organization_scope(statement, organization_a)
    assert organization_b not in statement.compile().params.values()


def test_candidate_query_is_scoped_to_organization():
    organization_a = uuid4()
    organization_b = uuid4()

    statement = apply_organization_scope(
        select(Candidate),
        Candidate,
        organization_a,
    )

    assert_organization_scope(statement, organization_a)
    assert organization_b not in statement.compile().params.values()


def test_unscoped_model_is_rejected():
    class UnscopedModel:
        pass

    with pytest.raises(TypeError):
        apply_organization_scope(
            select(Job),
            UnscopedModel,
            uuid4(),
        )


@pytest.mark.asyncio
async def test_jobs_endpoint_rejects_unauthenticated_requests(client):
    response = await client.get("/api/v1/jobs/")

    assert response.status_code == 401
