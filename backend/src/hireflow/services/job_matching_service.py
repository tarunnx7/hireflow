import re
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from hireflow.core.resume_storage import read_file
from hireflow.models.candidate import Candidate
from hireflow.models.enums import JobStatus
from hireflow.models.job import Job
from hireflow.models.resume import Resume
from hireflow.services.resume_parser_service import (
    extract_resume_text,
    extract_skills,
    extract_years_of_experience,
)

STOP_WORDS = {
    "a",
    "an",
    "and",
    "are",
    "as",
    "at",
    "be",
    "by",
    "for",
    "from",
    "has",
    "have",
    "in",
    "is",
    "it",
    "of",
    "on",
    "or",
    "our",
    "that",
    "the",
    "their",
    "this",
    "to",
    "we",
    "will",
    "with",
    "you",
    "your",
    "years",
    "year",
    "work",
    "working",
    "role",
    "job",
    "candidate",
    "team",
    "responsibilities",
    "requirements",
    "required",
    "preferred",
    "ability",
    "strong",
    "good",
    "excellent",
    "knowledge",
    "experience",
    "including",
    "using",
    "develop",
    "developing",
}

PREFERRED_INDICATORS = (
    "preferred",
    "nice to have",
    "good to have",
    "bonus",
    "optional",
    "desirable",
    "advantage",
    "plus",
)


def normalize_words(text: str) -> set[str]:
    return {
        word.lower()
        for word in re.findall(r"[a-zA-Z0-9+#.]+", text)
        if len(word) > 1 and word.lower() not in STOP_WORDS
    }


def extract_required_years(text: str) -> float | None:
    patterns = [
        r"(\d+(?:\.\d+)?)\s*\+?\s*years?\s+of\s+(?:relevant\s+)?experience",
        r"minimum\s+(?:of\s+)?(\d+(?:\.\d+)?)\s*\+?\s*years?",
        r"at\s+least\s+(\d+(?:\.\d+)?)\s*\+?\s*years?",
        r"(\d+(?:\.\d+)?)\s*\+?\s*years?\s+(?:of\s+)?(?:relevant\s+)?experience",
    ]

    normalized_text = text.lower()

    for pattern in patterns:
        match = re.search(pattern, normalized_text)

        if match:
            return float(match.group(1))

    return None


def calculate_experience_score(
    candidate_years: float | None,
    required_years: float | None,
) -> float:
    if candidate_years is None:
        return 0.0

    if required_years is None or required_years <= 0:
        return 100.0

    return round(
        min(candidate_years / required_years, 1.0) * 100,
        2,
    )


def _get_skill_context(text: str, position: int) -> str:
    start = max(
        text.rfind(".", 0, position),
        text.rfind("\n", 0, position),
        text.rfind(";", 0, position),
    )

    end_positions = [
        index
        for index in (
            text.find(".", position),
            text.find("\n", position),
            text.find(";", position),
        )
        if index != -1
    ]

    end = min(end_positions) if end_positions else len(text)

    return text[start + 1 : end].lower()


def classify_job_skills(
    job_title: str,
    job_description: str,
) -> dict:
    description_skills = set(extract_skills(job_description))
    title_skills = set(extract_skills(job_title))

    required_skills = set(title_skills)
    preferred_skills = set()

    for skill in description_skills:
        pattern = re.compile(
            rf"(?<![a-z0-9]){re.escape(skill)}(?![a-z0-9])",
            re.IGNORECASE,
        )

        contexts = [
            _get_skill_context(job_description, match.start())
            for match in pattern.finditer(job_description)
        ]

        is_preferred = bool(contexts) and all(
            any(indicator in context for indicator in PREFERRED_INDICATORS)
            for context in contexts
        )

        if is_preferred and skill not in required_skills:
            preferred_skills.add(skill)
        else:
            required_skills.add(skill)

    return {
        "required_skills": sorted(required_skills),
        "preferred_skills": sorted(preferred_skills),
    }


def calculate_match(
    job_title: str,
    job_description: str,
    resume_text: str,
) -> dict:
    classified = classify_job_skills(
        job_title,
        job_description,
    )

    required_skills = set(classified["required_skills"])
    preferred_skills = set(classified["preferred_skills"])

    candidate_skills = set(extract_skills(resume_text))

    matched_required = sorted(required_skills & candidate_skills)
    missing_required = sorted(required_skills - candidate_skills)

    matched_preferred = sorted(preferred_skills & candidate_skills)
    missing_preferred = sorted(preferred_skills - candidate_skills)

    # Required skills: 80% of technical score.
    required_score = (
        len(matched_required) / len(required_skills) * 100 if required_skills else 0.0
    )

    # Preferred skills: 20% of technical score.
    preferred_score = (
        len(matched_preferred) / len(preferred_skills) * 100
        if preferred_skills
        else 0.0
    )

    # No identified skills must not produce artificial credit.
    if not required_skills and not preferred_skills:
        technical_score = 0.0
    else:
        technical_score = required_score * 0.80 + preferred_score * 0.20

    # Job relevance: 15%.
    job_keywords = normalize_words(f"{job_title} {job_description}")

    resume_keywords = normalize_words(resume_text)

    matched_keywords = job_keywords & resume_keywords

    relevance_score = (
        len(matched_keywords) / len(job_keywords) * 100 if job_keywords else 0.0
    )

    # Experience match: 20%.
    candidate_years = extract_years_of_experience(resume_text)
    required_years = extract_required_years(job_description)

    experience_score = calculate_experience_score(
        candidate_years,
        required_years,
    )

    # Overall weighted score.
    final_score = round(
        technical_score * 0.65 + relevance_score * 0.15 + experience_score * 0.20,
        2,
    )

    explanation = (
        f"Required skills: matched {len(matched_required)} "
        f"of {len(required_skills)}. "
        f"Preferred skills: matched {len(matched_preferred)} "
        f"of {len(preferred_skills)}. "
        f"Matched {len(matched_keywords)} of "
        f"{len(job_keywords)} relevant keywords. "
        f"Candidate experience: "
        f"{candidate_years if candidate_years is not None else 'Unknown'} years. "
        f"Required experience: "
        f"{required_years if required_years is not None else 'Not specified'} years."
    )

    return {
        "score": final_score,
        "matched_skills": sorted(set(matched_required + matched_preferred)),
        "missing_skills": sorted(set(missing_required + missing_preferred)),
        "matched_required_skills": matched_required,
        "missing_required_skills": missing_required,
        "matched_preferred_skills": matched_preferred,
        "missing_preferred_skills": missing_preferred,
        "explanation": explanation,
        "score_breakdown": {
            "required_skills": round(required_score, 2),
            "preferred_skills": round(preferred_score, 2),
            "technical_skills": round(technical_score, 2),
            "job_relevance": round(relevance_score, 2),
            "experience_evidence": round(experience_score, 2),
        },
    }


async def match_candidates_to_job(
    db: AsyncSession,
    job_id: UUID,
    organization_id: UUID,
    top_k: int = 10,
) -> dict:
    job = await db.scalar(
        select(Job).where(
            Job.id == job_id,
            Job.organization_id == organization_id,
        )
    )

    if job is None:
        raise LookupError("Job not found.")

    if job.status != JobStatus.OPEN:
        raise ValueError("Only open jobs can be matched.")

    statement = (
        select(Candidate, Resume)
        .join(
            Resume,
            (Resume.candidate_id == Candidate.id)
            & (Resume.organization_id == Candidate.organization_id),
        )
        .where(
            Candidate.organization_id == organization_id,
            Resume.organization_id == organization_id,
            Resume.is_current.is_(True),
        )
    )

    result = await db.execute(statement)

    matches = []

    for candidate, resume in result.all():
        try:
            content = read_file(resume.storage_key)

            resume_text = extract_resume_text(
                content,
                resume.file_extension,
            )

        except (OSError, ValueError):
            continue

        match = calculate_match(
            job_title=job.title,
            job_description=job.description,
            resume_text=resume_text,
        )

        matches.append(
            {
                "candidate_id": str(candidate.id),
                "candidate_name": candidate.full_name,
                **match,
            }
        )

    matches.sort(
        key=lambda item: item["score"],
        reverse=True,
    )

    return {
        "job_id": str(job.id),
        "total_candidates": len(matches),
        "matches": matches[:top_k],
    }
