import hashlib
import io
import os
import uuid
import zipfile
from pathlib import Path

from fastapi import HTTPException, UploadFile, status

from hireflow.core.config import settings

ALLOWED_EXTENSIONS = {
    ".pdf",
    ".doc",
    ".docx",
}

ALLOWED_CONTENT_TYPES = {
    ".pdf": "application/pdf",
    ".doc": "application/msword",
    ".docx": (
        "application/vnd.openxmlformats-officedocument.wordprocessingml.document"
    ),
}

PDF_SIGNATURE = b"%PDF-"
DOC_SIGNATURE = bytes.fromhex("D0CF11E0A1B11AE1")
DOCX_SIGNATURE = b"PK\x03\x04"


def get_storage_root() -> Path:
    root = Path(settings.RESUME_STORAGE_PATH).resolve()
    root.mkdir(parents=True, exist_ok=True)

    return root


def validate_filename(filename: str | None) -> tuple[str, str]:
    if not filename:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="A filename is required.",
        )

    clean_name = Path(filename.replace("\\", "/")).name

    if not clean_name or clean_name in {".", ".."}:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid filename.",
        )

    extension = Path(clean_name).suffix.lower()

    if extension not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=status.HTTP_415_UNSUPPORTED_MEDIA_TYPE,
            detail="Only PDF, DOC and DOCX files are supported.",
        )

    return clean_name, extension


def validate_file_signature(
    content: bytes,
    extension: str,
) -> None:
    valid = False

    if extension == ".pdf":
        valid = content.startswith(PDF_SIGNATURE)

    elif extension == ".doc":
        valid = content.startswith(DOC_SIGNATURE)

    elif extension == ".docx" and content.startswith(DOCX_SIGNATURE):
        try:
            with zipfile.ZipFile(io.BytesIO(content)) as archive:
                names = set(archive.namelist())

                valid = "[Content_Types].xml" in names and "word/document.xml" in names

        except (zipfile.BadZipFile, OSError):
            valid = False

    if not valid:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="The uploaded file does not match its extension.",
        )


async def read_and_validate_upload(
    upload: UploadFile,
) -> tuple[bytes, str, str, str]:
    filename, extension = validate_filename(upload.filename)

    expected_type = ALLOWED_CONTENT_TYPES[extension]

    if upload.content_type != expected_type:
        raise HTTPException(
            status_code=status.HTTP_415_UNSUPPORTED_MEDIA_TYPE,
            detail="The uploaded file has an invalid content type.",
        )

    maximum_size = settings.MAX_RESUME_SIZE_MB * 1024 * 1024

    content = await upload.read(maximum_size + 1)

    if not content:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="The uploaded file is empty.",
        )

    if len(content) > maximum_size:
        raise HTTPException(
            status_code=status.HTTP_413_CONTENT_TOO_LARGE,
            detail=(f"Resume size cannot exceed {settings.MAX_RESUME_SIZE_MB} MB."),
        )

    validate_file_signature(content, extension)

    checksum = hashlib.sha256(content).hexdigest()

    return content, filename, extension, checksum


def generate_storage_key(
    organization_id: uuid.UUID,
    candidate_id: uuid.UUID,
    extension: str,
) -> str:
    return f"{organization_id}/{candidate_id}/{uuid.uuid4().hex}{extension}"


def resolve_storage_path(storage_key: str) -> Path:
    root = get_storage_root()
    candidate_path = (root / storage_key).resolve()

    if not candidate_path.is_relative_to(root):
        raise ValueError("Invalid storage key.")

    return candidate_path


def save_file(storage_key: str, content: bytes) -> None:
    path = resolve_storage_path(storage_key)
    path.parent.mkdir(parents=True, exist_ok=True)

    temporary_path = path.with_name(f".{path.name}.{uuid.uuid4().hex}.tmp")

    try:
        with temporary_path.open("xb") as file:
            file.write(content)

        os.replace(temporary_path, path)

    finally:
        if temporary_path.exists():
            temporary_path.unlink()


def read_file(storage_key: str) -> bytes:
    path = resolve_storage_path(storage_key)

    if not path.is_file():
        raise FileNotFoundError("Resume file not found.")

    return path.read_bytes()


def delete_file(storage_key: str) -> None:
    path = resolve_storage_path(storage_key)

    if path.is_file():
        path.unlink()

    parent = path.parent
    root = get_storage_root()

    while parent != root and parent.is_relative_to(root):
        try:
            parent.rmdir()
        except OSError:
            break

        parent = parent.parent
