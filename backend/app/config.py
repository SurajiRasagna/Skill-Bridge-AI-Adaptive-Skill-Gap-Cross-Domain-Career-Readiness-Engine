import os
from pathlib import Path
from typing import Dict, Set

try:
    from dotenv import load_dotenv

    # Load SkillBridge_AI/backend/.env regardless of current working directory
    env_path = Path(__file__).resolve().parent.parent / ".env"
    load_dotenv(dotenv_path=env_path)
except ImportError:
    pass


def get_gemini_api_key() -> str | None:
    raw = os.getenv("GEMINI_API_KEY")
    if not raw:
        return None
    cleaned = raw.strip().strip('"').strip("'")
    if not cleaned or cleaned.lower() in {"changeme", "none"}:
        return None
    return cleaned


def has_gemini_api_key() -> bool:
    return get_gemini_api_key() is not None


# ---------------------------------------------------------------------------
# Resume upload policy (shared by the API layer and the screening service).
# 25 MB comfortably accepts 10 MB+ phone photos, scanned PDFs, and WPS exports
# while still rejecting accidental video/archive uploads.
# ---------------------------------------------------------------------------
MAX_RESUME_UPLOAD_MB = 25
MAX_RESUME_UPLOAD_BYTES = MAX_RESUME_UPLOAD_MB * 1024 * 1024

RESUME_IMAGE_EXTENSIONS: Set[str] = {"png", "jpg", "jpeg", "webp", "bmp"}
RESUME_DOCUMENT_EXTENSIONS: Set[str] = {"pdf", "wps", "doc", "docx", "xml"}
RESUME_TEXT_EXTENSIONS: Set[str] = {"txt", "md", "rtf"}
SUPPORTED_RESUME_EXTENSIONS: Set[str] = (
    RESUME_IMAGE_EXTENSIONS | RESUME_DOCUMENT_EXTENSIONS | RESUME_TEXT_EXTENSIONS
)

# Declared MIME types browsers/OSes commonly send for resume uploads. Browsers
# are inconsistent for .wps/.doc (often application/octet-stream), so extension
# validation is the primary gate and MIME is used as a secondary signal.
RESUME_MIME_TYPES: Dict[str, str] = {
    "image/png": "png",
    "image/jpeg": "jpg",
    "image/jpg": "jpg",
    "image/webp": "webp",
    "image/bmp": "bmp",
    "image/x-bmp": "bmp",
    "image/x-ms-bmp": "bmp",
    "application/pdf": "pdf",
    "application/x-pdf": "pdf",
    "application/msword": "doc",
    "application/vnd.ms-word": "doc",
    "application/vnd.openxmlformats-officedocument.wordprocessingml.document": "docx",
    "application/vnd.ms-works": "wps",
    "application/wps-office.wps": "wps",
    "application/kswps": "wps",
    "application/vnd.kingsoft.wps": "wps",
    "application/rtf": "rtf",
    "text/plain": "txt",
    "text/markdown": "md",
    "application/xml": "xml",
    "text/xml": "xml",
    "application/octet-stream": "",  # deferred to extension validation
}

SUPPORTED_FORMAT_LABEL = "PDF, JPG/JPEG, PNG, WEBP, BMP, WPS Office (.wps/.doc/.docx) or TXT"


def max_resume_upload_label() -> str:
    return f"{MAX_RESUME_UPLOAD_MB} MB"
