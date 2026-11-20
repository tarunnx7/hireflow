from hireflow.services.job_matching_service import (
    calculate_experience_score,
    calculate_match,
    classify_job_skills,
    extract_required_years,
)

# --------------------------------------------------
# BASIC SKILL MATCHING TESTS
# --------------------------------------------------


def test_exact_skill_match():
    result = calculate_match(
        job_title="Python Backend Developer",
        job_description="We need Python, FastAPI, SQL and Docker skills.",
        resume_text="Python developer with FastAPI, SQL and Docker experience.",
    )

    assert result["score"] > 0

    assert set(result["matched_skills"]) == {
        "python",
        "fastapi",
        "sql",
        "docker",
    }

    assert result["missing_skills"] == []


def test_missing_skills():
    result = calculate_match(
        job_title="Backend Developer",
        job_description="Python, Django, PostgreSQL and Redis required.",
        resume_text="Python developer with Django experience.",
    )

    assert "python" in result["matched_skills"]
    assert "django" in result["matched_skills"]
    assert "postgresql" in result["missing_skills"]
    assert "redis" in result["missing_skills"]


def test_no_technical_skills():
    result = calculate_match(
        job_title="General Assistant",
        job_description="A reliable and responsible team member.",
        resume_text="Worked in a professional environment.",
    )

    assert result["matched_skills"] == []
    assert result["missing_skills"] == []
    assert result["score_breakdown"]["technical_skills"] == 0


# --------------------------------------------------
# EXPERIENCE MATCHING TESTS
# --------------------------------------------------


def test_experience_section_detection():
    with_experience = calculate_match(
        job_title="Python Developer",
        job_description="Python development required. 5 years of experience.",
        resume_text=(
            "Python developer.\n"
            "5 years of professional experience.\n"
            "WORK EXPERIENCE\n"
            "Software Developer at ABC Technologies."
        ),
    )

    without_experience = calculate_match(
        job_title="Python Developer",
        job_description="Python development required. 5 years of experience.",
        resume_text="Python developer with project experience.",
    )

    assert with_experience["score_breakdown"]["experience_evidence"] == 100

    assert without_experience["score_breakdown"]["experience_evidence"] == 0


def test_extract_required_years():
    assert extract_required_years("Minimum 5 years of experience required.") == 5.0


def test_extract_required_years_with_plus():
    assert extract_required_years("At least 3+ years of relevant experience.") == 3.0


def test_extract_required_years_not_specified():
    assert extract_required_years("Looking for a Python developer.") is None


def test_experience_score_full_match():
    assert calculate_experience_score(5, 5) == 100


def test_experience_score_exceeds_requirement():
    assert calculate_experience_score(8, 5) == 100


def test_experience_score_partial_match():
    assert calculate_experience_score(3, 5) == 60


def test_experience_score_unknown():
    assert calculate_experience_score(None, 5) == 0


def test_experience_score_without_requirement():
    assert calculate_experience_score(4, None) == 100


# --------------------------------------------------
# WEIGHTED SCORING TESTS
# --------------------------------------------------


def test_score_breakdown_weights():
    result = calculate_match(
        job_title="Python Developer",
        job_description="Python, SQL and Docker. 3 years of experience.",
        resume_text=(
            "Python, SQL and Docker.\n"
            "3 years of professional experience.\n"
            "WORK EXPERIENCE\n"
            "Backend Developer."
        ),
    )

    breakdown = result["score_breakdown"]

    expected_score = (
        breakdown["technical_skills"] * 0.65
        + breakdown["job_relevance"] * 0.15
        + breakdown["experience_evidence"] * 0.20
    )

    assert result["score"] == round(expected_score, 2)


def test_match_explanation_is_generated():
    result = calculate_match(
        job_title="Frontend Developer",
        job_description="React and JavaScript required.",
        resume_text="React and JavaScript developer.",
    )

    assert result["explanation"]
    assert "Matched" in result["explanation"]


def test_score_is_between_zero_and_hundred():
    result = calculate_match(
        job_title="Software Engineer",
        job_description="Python, Java, Docker and Kubernetes.",
        resume_text="HTML and CSS developer.",
    )

    assert 0 <= result["score"] <= 100


def test_score_breakdown_contains_all_components():
    result = calculate_match(
        job_title="Python Developer",
        job_description="Python, SQL and Docker.",
        resume_text="Python and SQL developer.",
    )

    assert set(result["score_breakdown"].keys()) == {
        "required_skills",
        "preferred_skills",
        "technical_skills",
        "job_relevance",
        "experience_evidence",
    }


# --------------------------------------------------
# REQUIRED AND PREFERRED SKILL TESTS
# --------------------------------------------------


def test_classify_required_and_preferred_skills():
    result = classify_job_skills(
        job_title="Python Developer",
        job_description=(
            "Required: Python, FastAPI and SQL.\nPreferred: Docker and Kubernetes."
        ),
    )

    assert "python" in result["required_skills"]
    assert "fastapi" in result["required_skills"]
    assert "sql" in result["required_skills"]

    assert "docker" in result["preferred_skills"]
    assert "kubernetes" in result["preferred_skills"]


def test_missing_preferred_skills_have_lower_impact():
    result = calculate_match(
        job_title="Python Developer",
        job_description=(
            "Required: Python and SQL.\nPreferred: Docker and Kubernetes."
        ),
        resume_text="Python and SQL developer.",
    )

    assert result["matched_required_skills"] == [
        "python",
        "sql",
    ]

    assert result["missing_preferred_skills"] == [
        "docker",
        "kubernetes",
    ]

    assert result["score_breakdown"]["required_skills"] == 100
    assert result["score_breakdown"]["preferred_skills"] == 0


def test_required_skills_are_not_misclassified_as_preferred():
    result = classify_job_skills(
        job_title="Python Developer",
        job_description=("Python is required.\nDocker is preferred."),
    )

    assert "python" in result["required_skills"]
    assert "docker" in result["preferred_skills"]


def test_preferred_skill_also_required_is_required():
    result = classify_job_skills(
        job_title="Python Developer",
        job_description=("Required: Docker.\nPreferred: Docker and Kubernetes."),
    )

    assert "docker" in result["required_skills"]
    assert "docker" not in result["preferred_skills"]
