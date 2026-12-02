import io
import re
from collections.abc import Iterable

from docx import Document
from pypdf import PdfReader

SKILL_ALIASES = {
    "nodejs": "node.js",
    "node js": "node.js",
    "reactjs": "react",
    "react.js": "react",
    "nextjs": "next.js",
    "postgres": "postgresql",
    "mongo": "mongodb",
    "k8s": "kubernetes",
    "scikit learn": "scikit-learn",
    "powerbi": "power bi",
    "restful api": "rest api",
    "ml": "machine learning",
    "ai": "artificial intelligence",
}

SKILL_DICTIONARY = {
    "python",
    "java",
    "javascript",
    "typescript",
    "c++",
    "c#",
    "go",
    "rust",
    "php",
    "ruby",
    "react",
    "angular",
    "vue",
    "next.js",
    "node.js",
    "express",
    "fastapi",
    "django",
    "flask",
    "spring boot",
    "mysql",
    "postgresql",
    "mongodb",
    "redis",
    "sqlite",
    "oracle",
    "html",
    "css",
    "tailwind",
    "docker",
    "kubernetes",
    "aws",
    "azure",
    "gcp",
    "git",
    "github",
    "linux",
    "machine learning",
    "deep learning",
    "artificial intelligence",
    "tensorflow",
    "pytorch",
    "scikit-learn",
    "pandas",
    "numpy",
    "power bi",
    "tableau",
    "excel",
    "sql",
    "rest api",
    "graphql",
    "microservices",
    "agile",
    "jira",
    "c",
    "jenkins",
    "terraform",
    "ansible",
    "kafka",
    "rabbitmq",
    "elasticsearch",
    "figma",
    "photoshop",
    "communication",
    "leadership",
    "problem solving",
}


SECTION_HEADERS = {
    "experience": (
        "experience",
        "work experience",
        "professional experience",
        "employment history",
        "work history",
    ),
    "education": (
        "education",
        "academic background",
        "educational qualifications",
    ),
    "projects": (
        "projects",
        "personal projects",
        "academic projects",
        "key projects",
    ),
    "certifications": (
        "certifications",
        "certificates",
        "licenses",
        "professional certifications",
    ),
}


def extract_pdf_text(content: bytes) -> str:
    try:
        reader = PdfReader(io.BytesIO(content))

        if reader.is_encrypted:
            raise ValueError("Encrypted PDFs are not supported.")

        return "\n".join(page.extract_text() or "" for page in reader.pages)

    except Exception as exc:
        raise ValueError("Unable to extract text from PDF.") from exc


def extract_docx_text(content: bytes) -> str:
    try:
        document = Document(io.BytesIO(content))

        parts = [
            paragraph.text.strip()
            for paragraph in document.paragraphs
            if paragraph.text.strip()
        ]

        # Include text contained in tables.
        for table in document.tables:
            for row in table.rows:
                cells = [cell.text.strip() for cell in row.cells if cell.text.strip()]

                if cells:
                    parts.append(" | ".join(cells))

        # Include headers and footers.
        for section in document.sections:
            for paragraph in section.header.paragraphs:
                if paragraph.text.strip():
                    parts.append(paragraph.text.strip())

            for paragraph in section.footer.paragraphs:
                if paragraph.text.strip():
                    parts.append(paragraph.text.strip())

        return "\n".join(parts)

    except Exception as exc:
        raise ValueError("Unable to extract text from DOCX.") from exc


def normalize_text(text: str) -> str:
    text = text.replace("\x00", " ")
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)

    return text.strip()


def extract_resume_text(
    content: bytes,
    extension: str,
) -> str:
    extension = extension.lower()

    if extension == ".pdf":
        text = extract_pdf_text(content)

    elif extension == ".docx":
        text = extract_docx_text(content)

    else:
        raise ValueError("Text extraction currently supports PDF and DOCX files only.")

    text = normalize_text(text)

    if not text:
        raise ValueError("No extractable text found in the resume.")

    return text


def extract_email(text: str) -> str | None:
    match = re.search(
        r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b",
        text,
    )

    return match.group(0).lower() if match else None


def extract_phone(text: str) -> str | None:
    patterns = [
        r"(?<!\w)\+\d[\d\s().-]{7,18}\d(?!\w)",
        r"(?<!\w)\d{10}(?!\w)",
    ]

    for pattern in patterns:
        match = re.search(pattern, text)

        if match:
            return re.sub(
                r"\s+",
                " ",
                match.group(0).strip(),
            )

    return None


def extract_location(text: str) -> str | None:
    patterns = [
        r"(?im)^(?:location|address|based in)\s*[:\-]\s*(.+)$",
        r"(?im)^(?:city)\s*[:\-]\s*(.+)$",
    ]

    for pattern in patterns:
        match = re.search(pattern, text)

        if match:
            return match.group(1).strip()[:150]

    return None


def extract_full_name(text: str) -> str | None:
    ignored = {
        "resume",
        "curriculum vitae",
        "professional summary",
        "profile",
        "contact",
        "experience",
        "education",
        "skills",
    }

    for line in text.splitlines()[:12]:
        candidate = line.strip()

        if not candidate:
            continue

        if candidate.lower() in ignored:
            continue

        if "@" in candidate or re.search(r"\d", candidate):
            continue

        words = candidate.split()

        if (
            2 <= len(words) <= 5
            and len(candidate) <= 80
            and all(re.fullmatch(r"[A-Za-z][A-Za-z.'-]*", word) for word in words)
        ):
            return candidate

    return None


def normalize_skill(skill: str) -> str:
    normalized = skill.lower().strip()

    return SKILL_ALIASES.get(
        normalized,
        normalized,
    )


def extract_skills(text: str) -> list[str]:
    normalized_text = text.lower()

    for alias, canonical in SKILL_ALIASES.items():
        normalized_text = re.sub(
            rf"(?<![a-z0-9]){re.escape(alias)}(?![a-z0-9])",
            canonical,
            normalized_text,
        )

    found = set()

    for skill in SKILL_DICTIONARY:
        pattern = (
            rf"(?<![a-z0-9])"
            rf"{re.escape(skill)}"
            rf"(?![a-z0-9])"
        )

        if re.search(pattern, normalized_text):
            found.add(skill)

    return sorted(found)


def extract_section(
    text: str,
    section_names: Iterable[str],
) -> list[str]:
    lines = text.splitlines()

    target_names = {name.lower() for name in section_names}

    section_lines = []
    capturing = False

    all_headers = {name for names in SECTION_HEADERS.values() for name in names}

    for line in lines:
        cleaned = line.strip().lower()
        cleaned = cleaned.strip(":|- ")

        if cleaned in target_names:
            capturing = True
            continue

        if capturing and cleaned in all_headers:
            break

        if capturing and line.strip():
            section_lines.append(line.strip())

    return section_lines


def extract_experience(text: str) -> list[dict]:
    lines = extract_section(
        text,
        SECTION_HEADERS["experience"],
    )

    entries = []

    for line in lines:
        if len(line) < 5:
            continue

        entries.append(
            {
                "description": line[:1000],
            }
        )

    return entries[:20]


def extract_education(text: str) -> list[dict]:
    lines = extract_section(
        text,
        SECTION_HEADERS["education"],
    )

    entries = []

    for line in lines:
        if len(line) < 4:
            continue

        entries.append(
            {
                "description": line[:1000],
            }
        )

    return entries[:15]


def extract_projects(text: str) -> list[dict]:
    lines = extract_section(
        text,
        SECTION_HEADERS["projects"],
    )

    entries = []

    for line in lines:
        if len(line) < 4:
            continue

        entries.append(
            {
                "description": line[:1000],
            }
        )

    return entries[:20]


def extract_certifications(text: str) -> list[str]:
    return extract_section(
        text,
        SECTION_HEADERS["certifications"],
    )[:20]


def extract_professional_summary(text: str) -> str | None:
    lines = extract_section(
        text,
        (
            "summary",
            "professional summary",
            "profile",
            "career objective",
            "objective",
        ),
    )

    if not lines:
        return None

    return " ".join(lines)[:2000]


def extract_years_of_experience(text: str) -> float | None:
    patterns = [
        r"(\d+(?:\.\d+)?)\s*\+?\s*years?\s+of\s+(?:professional\s+)?experience",
        r"experience\s+of\s+(\d+(?:\.\d+)?)\s*\+?\s*years?",
        r"(\d+(?:\.\d+)?)\s*\+?\s*years?\s+experience",
    ]

    normalized_text = text.lower()

    for pattern in patterns:
        match = re.search(pattern, normalized_text)

        if match:
            return float(match.group(1))

    return None


def parse_resume(
    content: bytes,
    extension: str,
) -> dict:
    text = extract_resume_text(content, extension)

    return {
        "personal_information": {
            "full_name": extract_full_name(text),
            "email": extract_email(text),
            "phone": extract_phone(text),
            "location": extract_location(text),
        },
        "professional_summary": extract_professional_summary(text),
        "email": extract_email(text),
        "phone": extract_phone(text),
        "skills": extract_skills(text),
        "experience": extract_experience(text),
        "education": extract_education(text),
        "projects": extract_projects(text),
        "certifications": extract_certifications(text),
        "years_of_experience": extract_years_of_experience(text),
        "text": text,
        "word_count": len(text.split()),
    }