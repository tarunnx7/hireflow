from datetime import UTC, datetime, time, timedelta
from uuid import UUID

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from hireflow.models.application import Application
from hireflow.models.candidate import Candidate
from hireflow.models.enums import (
    ApplicationStatus,
    InterviewStatus,
    JobStatus,
)
from hireflow.models.interview import Interview
from hireflow.models.job import Job


def get_date_range(start_date=None, end_date=None):
    filters = []

    if start_date:
        start = datetime.combine(
            start_date,
            time.min,
            tzinfo=UTC,
        )
        filters.append(start)

    if end_date:
        end = datetime.combine(
            end_date + timedelta(days=1),
            time.min,
            tzinfo=UTC,
        )
        filters.append(end)

    return filters


async def get_dashboard_metrics(
    db: AsyncSession,
    organization_id: UUID,
    start_date=None,
    end_date=None,
):
    date_range = get_date_range(start_date, end_date)

    application_filters = [
        Candidate.organization_id == organization_id,
        Job.organization_id == organization_id,
    ]

    if date_range:
        if start_date:
            application_filters.append(Application.applied_at >= date_range[0])
        if end_date:
            application_filters.append(
                Application.applied_at
                < (
                    datetime.combine(
                        end_date + timedelta(days=1),
                        time.min,
                        tzinfo=UTC,
                    )
                )
            )

    application_query = (
        select(Application)
        .join(Candidate, Application.candidate_id == Candidate.id)
        .join(Job, Application.job_id == Job.id)
        .where(*application_filters)
    )

    total_applications = (
        await db.scalar(select(func.count()).select_from(application_query.subquery()))
        or 0
    )

    pipeline_result = await db.execute(
        select(
            Application.status,
            func.count(Application.id),
        )
        .join(Candidate, Application.candidate_id == Candidate.id)
        .join(Job, Application.job_id == Job.id)
        .where(*application_filters)
        .group_by(Application.status)
    )

    pipeline = [
        {
            "status": application_status.value,
            "count": count,
        }
        for application_status, count in pipeline_result.all()
    ]

    total_hired = sum(
        item["count"]
        for item in pipeline
        if item["status"] == ApplicationStatus.HIRED.value
    )

    total_rejected = sum(
        item["count"]
        for item in pipeline
        if item["status"] == ApplicationStatus.REJECTED.value
    )

    total_jobs = (
        await db.scalar(
            select(func.count(Job.id)).where(
                Job.organization_id == organization_id,
            )
        )
        or 0
    )

    open_jobs = (
        await db.scalar(
            select(func.count(Job.id)).where(
                Job.organization_id == organization_id,
                Job.status == JobStatus.OPEN,
            )
        )
        or 0
    )

    total_candidates = (
        await db.scalar(
            select(func.count(Candidate.id)).where(
                Candidate.organization_id == organization_id,
            )
        )
        or 0
    )

    interview_filters = [
        Candidate.organization_id == organization_id,
        Job.organization_id == organization_id,
    ]

    if start_date:
        interview_filters.append(
            Interview.scheduled_at
            >= datetime.combine(
                start_date,
                time.min,
                tzinfo=UTC,
            )
        )

    if end_date:
        interview_filters.append(
            Interview.scheduled_at
            < datetime.combine(
                end_date + timedelta(days=1),
                time.min,
                tzinfo=UTC,
            )
        )

    interview_result = await db.execute(
        select(
            Interview.status,
            func.count(Interview.id),
        )
        .join(Application, Interview.application_id == Application.id)
        .join(Candidate, Application.candidate_id == Candidate.id)
        .join(Job, Application.job_id == Job.id)
        .where(*interview_filters)
        .group_by(Interview.status)
    )

    interview_counts = {
        interview_status.value: count
        for interview_status, count in interview_result.all()
    }

    total_interviews = sum(interview_counts.values())

    interviews = {
        "total": total_interviews,
        "scheduled": interview_counts.get(
            InterviewStatus.SCHEDULED.value,
            0,
        ),
        "completed": interview_counts.get(
            InterviewStatus.COMPLETED.value,
            0,
        ),
        "cancelled": interview_counts.get(
            InterviewStatus.CANCELLED.value,
            0,
        ),
    }

    job_result = await db.execute(
        select(
            Job.id,
            Job.title,
            func.count(Application.id).label("total_applications"),
            func.sum(
                func.if_(
                    Application.status == ApplicationStatus.HIRED,
                    1,
                    0,
                )
            ).label("hired"),
            func.sum(
                func.if_(
                    Application.status == ApplicationStatus.REJECTED,
                    1,
                    0,
                )
            ).label("rejected"),
        )
        .outerjoin(
            Application,
            Application.job_id == Job.id,
        )
        .where(Job.organization_id == organization_id)
        .group_by(Job.id, Job.title)
        .order_by(func.count(Application.id).desc())
        .limit(5)
    )

    top_jobs = [
        {
            "job_id": row.id,
            "job_title": row.title,
            "total_applications": row.total_applications,
            "hired": row.hired or 0,
            "rejected": row.rejected or 0,
        }
        for row in job_result.all()
    ]

    hiring_rate = (
        round(total_hired / total_applications * 100, 2) if total_applications else 0.0
    )

    return {
        "total_jobs": total_jobs,
        "open_jobs": open_jobs,
        "total_candidates": total_candidates,
        "total_applications": total_applications,
        "total_hired": total_hired,
        "total_rejected": total_rejected,
        "hiring_rate": hiring_rate,
        "pipeline": pipeline,
        "interviews": interviews,
        "top_jobs": top_jobs,
    }
