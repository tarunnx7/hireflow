from uuid import UUID

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from hireflow.models.enums import JobStatus
from hireflow.models.job import Job
from hireflow.models.organization import Organization


class PublicRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def get_organization_by_slug(
        self,
        slug: str,
    ) -> Organization | None:
        statement = select(Organization).where(Organization.slug == slug)

        result = await self.session.execute(statement)
        return result.scalar_one_or_none()

    async def list_open_jobs(
        self,
        organization_id: UUID,
        page: int = 1,
        page_size: int = 10,
    ) -> tuple[list[Job], int]:
        filters = (
            Job.organization_id == organization_id,
            Job.status == JobStatus.OPEN,
        )

        count_statement = select(func.count()).select_from(Job).where(*filters)

        total = await self.session.scalar(count_statement) or 0

        statement = (
            select(Job)
            .where(*filters)
            .order_by(Job.created_at.desc())
            .offset((page - 1) * page_size)
            .limit(page_size)
        )

        result = await self.session.execute(statement)
        jobs = list(result.scalars().all())

        return jobs, total

    async def get_open_job(
        self,
        organization_id: UUID,
        job_id: UUID,
    ) -> Job | None:
        statement = select(Job).where(
            Job.id == job_id,
            Job.organization_id == organization_id,
            Job.status == JobStatus.OPEN,
        )

        result = await self.session.execute(statement)
        return result.scalar_one_or_none()
