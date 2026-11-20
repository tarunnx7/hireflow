from io import BytesIO

from docx import Document

from hireflow.services.resume_parser_service import (
    extract_certifications,
    extract_education,
    extract_email,
    extract_experience,
    extract_full_name,
    extract_location,
    extract_phone,
    extract_professional_summary,
    extract_projects,
    extract_resume_text,
    extract_skills,
    parse_resume,
)


def create_docx(content: str) -> bytes:
    document = Document()

    for line in content.splitlines():
        document.add_paragraph(line)

    buffer = BytesIO()
    document.save(buffer)

    return buffer.getvalue()


def test_extract_email():
    text = "Contact me at developer@example.com"

    assert extract_email(text) == "developer@example.com"


def test_extract_phone():
    text = "Phone: +91 98765 43210"

    assert extract_phone(text) is not None


def test_extract_full_name():
    text = "John Smith\njohn@example.com\nSoftware Developer"

    assert extract_full_name(text) == "John Smith"


def test_extract_location():
    text = "John Smith\nLocation: Delhi, India\njohn@example.com"

    assert extract_location(text) == "Delhi, India"


def test_extract_skills():
    text = "Python, JavaScript, React, Node.js, PostgreSQL, Docker and AWS."

    skills = extract_skills(text)

    assert "python" in skills
    assert "javascript" in skills
    assert "react" in skills
    assert "node.js" in skills
    assert "postgresql" in skills
    assert "docker" in skills
    assert "aws" in skills


def test_extract_professional_summary():
    text = (
        "PROFESSIONAL SUMMARY\n"
        "Full stack developer with Python and React experience.\n"
        "WORK EXPERIENCE\n"
        "Software Engineer at ABC."
    )

    summary = extract_professional_summary(text)

    assert summary is not None
    assert "Full stack developer" in summary


def test_extract_experience():
    text = (
        "WORK EXPERIENCE\n"
        "Software Engineer at ABC Technologies\n"
        "Developed backend APIs using Python.\n"
        "EDUCATION\n"
        "Bachelor of Technology"
    )

    experience = extract_experience(text)

    assert len(experience) == 2
    assert "Software Engineer" in experience[0]["description"]


def test_extract_education():
    text = (
        "EDUCATION\n"
        "Bachelor of Technology - Computer Science\n"
        "ABC University\n"
        "PROJECTS\n"
        "HireFlow"
    )

    education = extract_education(text)

    assert len(education) == 2
    assert "Bachelor of Technology" in education[0]["description"]


def test_extract_projects():
    text = (
        "PROJECTS\n"
        "HireFlow - Recruitment Management Platform\n"
        "Built using FastAPI and React.\n"
        "CERTIFICATIONS\n"
        "AWS Certified Developer"
    )

    projects = extract_projects(text)

    assert len(projects) == 2
    assert "HireFlow" in projects[0]["description"]


def test_extract_certifications():
    text = (
        "CERTIFICATIONS\n"
        "AWS Certified Developer\n"
        "Python Professional Certificate\n"
        "PROJECTS\n"
        "HireFlow"
    )

    certifications = extract_certifications(text)

    assert len(certifications) == 2
    assert "AWS Certified Developer" in certifications


def test_extract_resume_text_from_docx():
    content = create_docx("John Smith\nPython Developer\njohn@example.com")

    text = extract_resume_text(content, ".docx")

    assert "John Smith" in text
    assert "Python Developer" in text


def test_parse_resume_returns_expected_fields():
    content = create_docx(
        "John Smith\n"
        "john@example.com\n"
        "Phone: +91 98765 43210\n"
        "Location: Delhi, India\n"
        "PROFESSIONAL SUMMARY\n"
        "Python developer with backend experience.\n"
        "SKILLS\n"
        "Python, FastAPI, SQL, Docker\n"
        "WORK EXPERIENCE\n"
        "Backend Developer at ABC."
    )

    parsed = parse_resume(content, ".docx")

    assert parsed["personal_information"]["full_name"] == "John Smith"
    assert parsed["email"] == "john@example.com"
    assert parsed["phone"] is not None
    assert "python" in parsed["skills"]
    assert parsed["professional_summary"] is not None
    assert len(parsed["experience"]) > 0
    assert parsed["word_count"] > 0


def test_unsupported_file_extension():
    try:
        extract_resume_text(b"sample", ".txt")
        assert False, "Expected ValueError"
    except ValueError as exc:
        assert "supports PDF and DOCX" in str(exc)


def test_empty_docx_is_rejected():
    content = create_docx("")

    try:
        extract_resume_text(content, ".docx")
        assert False, "Expected ValueError"
    except ValueError as exc:
        assert "No extractable text" in str(exc)


from hireflow.services.resume_parser_service import (
    extract_years_of_experience,
)


def test_extract_years_of_experience():
    assert extract_years_of_experience("5 years of professional experience") == 5.0


def test_extract_fractional_years_of_experience():
    assert (
        extract_years_of_experience("2.5 years experience in Python development") == 2.5
    )


def test_extract_years_with_plus_sign():
    assert extract_years_of_experience("3+ years of experience") == 3.0


def test_years_of_experience_not_available():
    assert extract_years_of_experience("Python developer with backend projects") is None
