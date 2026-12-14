"""Resume image extraction, role-aligned word optimization, and preparation roadmaps.

The module is deliberately fallback-first: Gemini multimodal extraction is used when
a key is configured, local OCR is attempted next, and a structured, editable sample
resume is returned when both are unavailable. Every downstream rewrite and roadmap
is deterministic so the endpoint stays useful offline.
"""

from __future__ import annotations

import base64
import html
import io
import os
import re
import zipfile
from datetime import datetime, timezone
from pathlib import Path
from typing import Dict, List, Optional, Tuple

import httpx
from PIL import Image, ImageOps, UnidentifiedImageError

from app.config import (
    MAX_RESUME_UPLOAD_BYTES,
    MAX_RESUME_UPLOAD_MB,
    RESUME_DOCUMENT_EXTENSIONS,
    RESUME_IMAGE_EXTENSIONS,
    RESUME_MIME_TYPES,
    RESUME_TEXT_EXTENSIONS,
    SUPPORTED_FORMAT_LABEL,
    SUPPORTED_RESUME_EXTENSIONS,
    get_gemini_api_key,
)
from app.data.taxonomy import ROLE_MATRIX, SKILL_TAXONOMY
from app.models import (
    ResumeOptimizerResponse,
    ResumePreparationPhase,
    ResumePreparationSkill,
    ResumePreparationWeek,
    ResumeWordChange,
    RoleDefinition,
    RoleId,
    ScreeningEvidenceItem,
    ScreeningKeywordGap,
    SkillGapItem,
    SkillScoreEntry,
)
from app.services.nlp_engine import extract_skills_from_text
from app.services.roadmap_engine import build_full_analysis

MIN_TEXT_CHARS = 20
MAX_TEXT_CHARS = 20000
SUPPORTED_FORMATS = {
    "PNG": "image/png",
    "JPEG": "image/jpeg",
    "WEBP": "image/webp",
    "BMP": "image/bmp",
}

DEFAULT_SCREEN_PROMPT = (
    "Extract every piece of resume text from this file verbatim. Preserve section headings, "
    "bullet lines, company names, dates, tools, and numbers. Do not summarize, rewrite, explain, "
    "or add commentary. Return plain text only."
)


class ResumeUploadError(ValueError):
    """Validation failure carrying the HTTP status the API should return."""

    def __init__(self, message: str, status_code: int = 400) -> None:
        super().__init__(message)
        self.status_code = status_code

_KEYWORD_DISPLAY = {
    "python": "Python",
    "sql_databases": "SQL",
    "data_wrangling": "pandas",
    "statistics_experimentation": "A/B experimentation",
    "machine_learning": "scikit-learn",
    "deep_learning": "PyTorch",
    "llm_rag_systems": "RAG/LLM evaluation",
    "mlops_deployment": "MLOps",
    "api_backend": "REST APIs",
    "auth_security": "OAuth2 security",
    "docker_containers": "Docker",
    "cloud_kubernetes": "Kubernetes/Terraform",
    "system_design_caching": "distributed caching",
    "observability_cicd": "CI/CD & observability",
    "react_typescript": "React/TypeScript",
    "frontend_ui_accessibility": "accessible UI",
    "data_visualization": "BI dashboards",
    "testing_git_workflow": "pytest & Git",
    "embedded_c_firmware": "embedded C/RTOS",
    "vlsi_hardware_design": "SystemVerilog RTL",
    "iot_robotics": "MQTT/sensor fusion",
    "cad_bim_modeling": "Revit/BIM",
    "engineering_simulation": "MATLAB/Simulink",
    "industrial_automation": "PLC/SCADA",
    "qa_test_automation": "Playwright/pytest",
    "business_analytics": "forecasting/unit economics",
    "data_engineering_pipelines": "Airflow/dbt",
}

_ROLE_STYLE = {
    "ai": {
        "verb": "Engineered",
        "tail": "using Python, scikit-learn/PyTorch, and measurable evaluation metrics",
    },
    "data": {
        "verb": "Modeled",
        "tail": "using SQL, Python/pandas, and stakeholder-ready dashboards",
    },
    "bim": {
        "verb": "Coordinated",
        "tail": "using Revit/BIM data, Python automation, and SQL dashboards",
    },
    "sim": {
        "verb": "Automated",
        "tail": "using Python, Docker, and CI/CD for validated simulation workflows",
    },
    "sdet": {
        "verb": "Automated",
        "tail": "with Playwright/pytest suites and CI quality gates",
    },
    "edge": {
        "verb": "Built",
        "tail": "with Python/MQTT device telemetry, Docker, and CI/CD",
    },
    "cloud": {
        "verb": "Engineered",
        "tail": "as resilient REST services with SQL, Kubernetes, and observability",
    },
    "fullstack": {
        "verb": "Built",
        "tail": "with React/TypeScript, tested REST APIs, SQL, and CI/CD",
    },
    "default": {
        "verb": "Engineered",
        "tail": "with Python, SQL, Git, and CI/CD",
    },
}

_DOMAIN_LABELS = {
    "hardware": "hardware & embedded",
    "civil": "civil & site delivery",
    "mechanical": "mechanical design",
    "business": "business & operations",
    "software": "software & data",
}


def _role_group(role_id: RoleId) -> str:
    if role_id == "ai_ml_engineer":
        return "ai"
    if role_id == "bim_construction_tech":
        return "bim"
    if role_id == "simulation_devops":
        return "sim"
    if role_id == "sdet_automation":
        return "sdet"
    if role_id == "edge_software_dev":
        return "edge"
    if role_id in {"data_analyst", "product_data_engineer", "python_backend_dev"}:
        return "data"
    if role_id in {"cloud_backend_engineer", "backend_distributed"}:
        return "cloud"
    if role_id == "fullstack_dev":
        return "fullstack"
    return "default"


# Curated cross-domain rewrites: triggers are weak/legacy resume phrases and each
# destination group receives role-aligned engineering language.
_CURATED_RULES: List[Dict[str, object]] = [
    {
        "triggers": ["managed site schedules", "managed site schedule", "site schedules"],
        "by_group": {
            "ai": "modeled project schedule and cost data in Python/pandas and evaluated forecasting error metrics",
            "data": "modeled construction schedule data in SQL and automated progress analytics with Python dashboards",
            "bim": "coordinated federated BIM models and automated schedule/quantity takeoff with Revit, Navisworks, Python & SQL",
            "sdet": "automated construction reporting regression checks with Playwright/pytest and CI quality gates",
            "edge": "streamed site telemetry into Python/MQTT dashboards and automated schedule alerts",
            "sim": "automated construction simulation and reporting workflows with Python, Docker & CI/CD",
            "cloud": "modeled project schedules as SQL-backed services with REST APIs and CI/CD",
            "fullstack": "built React/SQL schedule dashboards with tested REST APIs and CI/CD",
            "default": "orchestrated construction schedules and automated progress reporting with Python, SQL and dashboards",
        },
    },
    {
        "triggers": ["used excel", "tracked kpis", "excel to prepare"],
        "by_group": {
            "ai": "engineered Python/pandas feature pipelines and evaluated model metrics on operational data",
            "data": "modeled KPI forecasts in Python/pandas and SQL and published stakeholder-ready dashboards",
            "bim": "automated BIM quantity and cost models with Python and SQL dashboards",
            "sdet": "validated data-driven test coverage with SQL and pytest quality reporting",
            "edge": "modeled device telemetry in Python/SQL and automated operational alerts",
            "sim": "automated simulation data reduction with Python/pandas and validation plots",
            "cloud": "built SQL reporting services with automated refreshes, tests, and CI/CD",
            "fullstack": "implemented SQL-backed reporting views with tested APIs and accessible dashboards",
            "default": "modeled operational data in Python/pandas and SQL with automated reporting",
        },
    },
    {
        "triggers": [
            "worked on cad models",
            "cad models",
            "revised mechanical drawings",
            "revit models",
            "supported design reviews",
        ],
        "by_group": {
            "ai": "converted CAD and sensor geometry into Python feature pipelines for ML experiments",
            "data": "extracted CAD/BIM quantities into SQL models and automated analytics dashboards",
            "bim": "authored coordinated Revit/BIM models with clash detection and automated quantity takeoff",
            "sdet": "automated CAD and report regression checks with pytest and CI quality gates",
            "edge": "deployed CAD and device data services with Python, MQTT and Docker",
            "sim": "automated CAD/CAE simulation pipelines with Python, Docker and CI/CD",
            "cloud": "containerized CAD processing services with Docker, Kubernetes and CI/CD",
            "fullstack": "built CAD/BIM review interfaces with React, REST APIs, SQL and tests",
            "default": "modeled parametric CAD data and automated engineering workflows with Python",
        },
    },
    {
        "triggers": ["tested pcb boards manually", "tested pcb boards", "pcb boards manually"],
        "by_group": {
            "ai": "automated hardware validation pipelines in Python/pytest and analyzed device telemetry for ML anomaly detection",
            "data": "analyzed PCB test telemetry with Python, pandas and SQL and reported failure trends",
            "bim": "automated equipment and commissioning checks with Python and structured test evidence",
            "sdet": "automated hardware regression suites with Python, pytest and GitHub Actions CI",
            "edge": "automated hardware validation pipelines in Python, pytest and CI with MQTT telemetry and Docker",
            "sim": "automated hardware-in-the-loop test benches with Python, Docker and CI/CD",
            "cloud": "automated hardware test data services with Python, pytest, Docker and CI/CD",
            "fullstack": "automated hardware test reporting with Python, pytest and React/SQL dashboards",
            "default": "automated hardware validation pipelines in Python, pytest and CI",
        },
    },
    {
        "triggers": ["wrote basic scripts", "basic scripts", "ad-hoc reporting"],
        "by_group": {
            "ai": "built tested Python data pipelines for ML experimentation with Git and pytest",
            "data": "built tested Python and SQL analytics automation with Git-based CI",
            "bim": "built tested Python automation for BIM quantities and SQL reporting",
            "sdet": "built tested Playwright/pytest automation with CI quality gates",
            "edge": "built tested Python edge-service automation with Docker and CI/CD",
            "sim": "built tested Python automation for simulation workflows with Docker and CI",
            "cloud": "built tested Python services with Git, Docker and CI/CD",
            "fullstack": "built tested Python and TypeScript automation with Git and CI/CD",
            "default": "built tested Python automation with Git, pytest and CI/CD",
        },
    },
    {
        "triggers": ["manual testing", "tested web features manually", "tested prototypes manually"],
        "by_group": {
            "ai": "automated model and API regression checks with pytest and CI evaluation gates",
            "data": "automated SQL and dashboard regression checks with pytest and CI",
            "bim": "automated BIM and reporting validation checks with Python and CI",
            "sdet": "built Playwright/pytest automation with CI quality gates and flake quarantine",
            "edge": "automated device and API regression checks with pytest and CI",
            "sim": "automated simulation regression checks with Python and CI",
            "cloud": "automated API and infrastructure checks with pytest and CI/CD",
            "fullstack": "automated browser and API regression checks with Playwright, pytest and CI",
            "default": "automated regression coverage with pytest, Playwright and CI",
        },
    },
    {
        "triggers": [
            "assisted with reports",
            "prepared weekly operations updates",
            "assisted with quantity checks",
            "documented processes",
        ],
        "by_group": {
            "ai": "built Python reporting pipelines and model-evaluation dashboards for stakeholders",
            "data": "built SQL-backed KPI dashboards with Python/pandas and decision-ready insights",
            "bim": "automated BIM quantity and cost reports with Python and SQL",
            "sdet": "automated quality reports from pytest/Playwright runs and CI signals",
            "edge": "built device telemetry reports with Python, MQTT and SQL",
            "sim": "automated simulation result summaries with Python and validation plots",
            "cloud": "built observability reports from CI/CD and SQL service metrics",
            "fullstack": "shipped SQL-backed reporting dashboards with tested React APIs",
            "default": "automated reporting with Python, SQL and dashboards",
        },
    },
    {
        "triggers": ["worked on firmware", "firmware for stm32", "documented uart"],
        "by_group": {
            "ai": "engineered embedded C/RTOS firmware data pipelines and Python feature extraction for ML evaluation",
            "data": "analyzed firmware and device telemetry with Python, pandas and SQL",
            "bim": "integrated device and commissioning telemetry into BIM handover records",
            "sdet": "validated firmware behavior with automated hardware-in-the-loop pytest suites and CI gates",
            "edge": "developed embedded C/RTOS firmware with Python/MQTT telemetry and Docker-based edge deployment",
            "sim": "automated hardware-in-the-loop firmware simulations with Python, Docker and CI/CD",
            "cloud": "connected embedded devices to cloud APIs with observability and CI/CD",
            "fullstack": "exposed device telemetry through tested REST APIs and React dashboards",
            "default": "developed embedded C/RTOS firmware and automated validation with Python and CI",
        },
    },
    {
        "triggers": ["helped the team", "supported senior engineers", "coordinated with vendors"],
        "by_group": {
            "ai": "partnered with data and product teams to define evaluated ML experiments and reproducible pipelines",
            "data": "partnered with product and engineering stakeholders to define SQL KPIs and validated dashboards",
            "bim": "coordinated multi-discipline BIM teams and resolved clashes with Navisworks",
            "sdet": "partnered with developers to embed pytest/Playwright quality gates in CI",
            "edge": "partnered with firmware and cloud teams to ship monitored edge releases",
            "sim": "partnered with design and test teams to automate validated simulation workflows",
            "cloud": "partnered with platform teams to ship observable, tested deployments",
            "fullstack": "partnered with design and backend teams to ship reviewed, tested features",
            "default": "partnered with cross-functional teams using Git-based code review and CI/CD delivery",
        },
    },
    {
        "triggers": ["worked on rest endpoints", "internal dashboards"],
        "by_group": {
            "ai": "built feature-serving APIs and monitoring for evaluated ML services",
            "data": "built SQL-backed analytics APIs and validated dashboards",
            "bim": "built BIM data APIs and construction dashboards",
            "sdet": "added contract and API regression tests with CI reporting",
            "edge": "built device-facing APIs with telemetry, Docker and CI/CD",
            "sim": "built simulation APIs with automated validation and CI/CD",
            "cloud": "implemented resilient REST APIs with SQL, caching, tests and observability",
            "fullstack": "implemented tested REST endpoints with React integration and SQL",
            "default": "implemented tested REST endpoints with SQL and CI",
        },
    },
]

_WEAK_PATTERNS = [
    (r"\bresponsible for\b", "owned"),
    (r"\bhelped (?:the )?team\b", "partnered with cross-functional teams to deliver"),
    (r"\bassisted with\b", "delivered"),
    (r"\bworked on\b", "engineered"),
    (r"\bmanaged\b", "orchestrated"),
    (r"\bused\b", "applied"),
    (r"\bwrote\b", "built"),
]

_FALLBACK_SAMPLES = {
    "hardware": (
        "Jordan Lee — Hardware & Firmware Engineer\n\n"
        "SUMMARY\n"
        "Hands-on hardware engineer with 3 years bringing up microcontroller boards and lab instrumentation.\n\n"
        "EXPERIENCE\n"
        "- Tested PCB boards manually and logged failures in spreadsheets.\n"
        "- Wrote basic scripts to move test data between lab PCs.\n"
        "- Worked on firmware for STM32 sensors and documented UART/I2C results.\n"
        "- Supported senior engineers during board bring-up and lab validation.\n\n"
        "SKILLS\n"
        "Embedded C, STM32, UART, I2C, MATLAB, Python, Git, Excel"
    ),
    "civil": (
        "Priya Shah — Civil Site Engineer\n\n"
        "SUMMARY\n"
        "Site engineer with 4 years coordinating commercial construction delivery and BIM models.\n\n"
        "EXPERIENCE\n"
        "- Managed site schedules and coordinated subcontractor progress across two commercial projects.\n"
        "- Used Excel to prepare weekly progress and cost reports.\n"
        "- Worked on CAD models and marked up drawing revisions for the site team.\n"
        "- Assisted with quantity checks and inspected structural work against drawings.\n\n"
        "SKILLS\n"
        "AutoCAD, Revit, BIM, Primavera P6, Excel, SQL, Python, MATLAB"
    ),
    "mechanical": (
        "Mateo Ruiz — Mechanical Design Engineer\n\n"
        "SUMMARY\n"
        "Mechanical design engineer with 4 years of SolidWorks, FEA and production automation experience.\n\n"
        "EXPERIENCE\n"
        "- Worked on CAD models and revised mechanical drawings in SolidWorks.\n"
        "- Tested prototypes manually and recorded results in Excel.\n"
        "- Used MATLAB for basic calculations and wrote basic scripts for reports.\n"
        "- Coordinated with vendors and supported design reviews for automated cells.\n\n"
        "SKILLS\n"
        "SolidWorks, ANSYS, MATLAB, Simulink, Python, Excel, Git"
    ),
    "business": (
        "Sam Rivera — Business Operations Analyst\n\n"
        "SUMMARY\n"
        "Operations analyst with 3 years supporting revenue reporting and process improvement.\n\n"
        "EXPERIENCE\n"
        "- Assisted with reports and prepared weekly operations updates for leadership.\n"
        "- Used Excel to track KPIs and reconcile finance variances.\n"
        "- Wrote basic scripts to combine CSV exports.\n"
        "- Helped the team prioritize requests and document processes.\n\n"
        "SKILLS\n"
        "Excel, SQL, Python, Tableau, forecasting, KPI reporting, Git"
    ),
    "software": (
        "Alex Morgan — Software & Data Analyst\n\n"
        "SUMMARY\n"
        "Software analyst with 2 years supporting internal dashboards and release testing.\n\n"
        "EXPERIENCE\n"
        "- Wrote basic scripts for data cleanup and ad-hoc reporting.\n"
        "- Manual testing of web features before release.\n"
        "- Helped the team troubleshoot bugs and document fixes.\n"
        "- Worked on REST endpoints and SQL queries for internal dashboards.\n\n"
        "SKILLS\n"
        "Python, SQL, Git, REST APIs, pytest, React, Docker"
    ),
}


def _normalize_text(text: str) -> str:
    cleaned = (text or "").replace("\r\n", "\n").replace("\r", "\n")
    cleaned = re.sub(r"```(?:text|plaintext)?", "", cleaned, flags=re.IGNORECASE).replace("```", "")
    cleaned = re.sub(r"^here is (?:the )?(?:extracted )?(?:resume )?text:\s*$", "", cleaned, flags=re.IGNORECASE | re.MULTILINE)
    lines = [line.rstrip() for line in cleaned.splitlines()]
    normalized: List[str] = []
    blank_run = 0
    for line in lines:
        if line.strip():
            blank_run = 0
            normalized.append(line)
        else:
            blank_run += 1
            if blank_run <= 1:
                normalized.append("")
    return "\n".join(normalized).strip()[:MAX_TEXT_CHARS]


def _detect_extension(filename: Optional[str], mime_type: Optional[str]) -> str:
    """Resolve the upload's extension, falling back to its declared MIME type."""
    ext = Path(filename or "").suffix.lower().lstrip(".")
    if ext in SUPPORTED_RESUME_EXTENSIONS:
        return ext
    mapped = RESUME_MIME_TYPES.get((mime_type or "").lower().strip(), "")
    return mapped or ext


def _file_kind(ext: str) -> str:
    if ext in RESUME_IMAGE_EXTENSIONS:
        return "image"
    if ext == "pdf":
        return "pdf"
    if ext in RESUME_DOCUMENT_EXTENSIONS:
        return "document"
    if ext in RESUME_TEXT_EXTENSIONS:
        return "text"
    return "unknown"


def _inspect_image(image_bytes: bytes) -> Tuple[Dict[str, object], str]:
    if not image_bytes:
        raise ResumeUploadError("The uploaded image is empty.")

    try:
        with Image.open(io.BytesIO(image_bytes)) as probe:
            probe.verify()
        with Image.open(io.BytesIO(image_bytes)) as img:
            fmt = (img.format or "").upper()
            if fmt not in SUPPORTED_FORMATS:
                raise ResumeUploadError(
                    "Unsupported image format. Upload a PNG, JPG/JPEG, WEBP, or BMP resume image."
                )
            width, height = img.size
            mode = img.mode
    except UnidentifiedImageError as exc:
        raise ResumeUploadError(
            "Could not read that image. Upload a valid PNG, JPG/JPEG, WEBP, or BMP file."
        ) from exc
    except ResumeUploadError:
        raise
    except Exception as exc:
        raise ResumeUploadError(f"Could not inspect the uploaded image: {exc}") from exc

    metadata: Dict[str, object] = {
        "format": fmt,
        "mime_type": SUPPORTED_FORMATS[fmt],
        "width": width,
        "height": height,
        "mode": mode,
        "size_bytes": len(image_bytes),
    }
    return metadata, SUPPORTED_FORMATS[fmt]


def inspect_resume_upload(
    file_bytes: bytes,
    filename: Optional[str],
    mime_type: Optional[str],
) -> Tuple[Dict[str, object], str, str]:
    """Validate an upload against the 25 MB policy and return metadata, extension, kind.

    Raises ``ResumeUploadError`` (carrying an HTTP status) for empty, oversized,
    or unsupported uploads so the API can surface clear messages.
    """
    if not file_bytes:
        raise ResumeUploadError("The uploaded resume file is empty.")

    size = len(file_bytes)
    if size > MAX_RESUME_UPLOAD_BYTES:
        raise ResumeUploadError(
            f"Resume file exceeds the {MAX_RESUME_UPLOAD_MB} MB upload limit "
            f"({size / (1024 * 1024):.2f} MB received). Compress it or export a smaller copy.",
            413,
        )

    ext = _detect_extension(filename, mime_type)
    kind = _file_kind(ext)
    if kind == "unknown":
        raise ResumeUploadError(
            f"Unsupported file type ({'.' + ext if ext else 'unknown'}). Upload {SUPPORTED_FORMAT_LABEL}.",
            415,
        )

    metadata: Dict[str, object] = {
        "filename": filename or f"resume.{ext}",
        "extension": ext,
        "kind": kind,
        "declared_content_type": mime_type or "",
        "size_bytes": size,
        "size_mb": round(size / (1024 * 1024), 2),
        "max_size_mb": MAX_RESUME_UPLOAD_MB,
    }

    if kind == "image":
        image_meta, normalized_mime = _inspect_image(file_bytes)
        metadata.update(image_meta)
        metadata["mime_type"] = normalized_mime
    elif kind == "pdf":
        metadata["mime_type"] = "application/pdf"
        page_count, encrypted = _pdf_page_info(file_bytes)
        metadata["page_count"] = page_count
        metadata["encrypted"] = encrypted
    elif kind == "document":
        metadata["mime_type"] = mime_type or "application/octet-stream"
    else:
        metadata["mime_type"] = mime_type or "text/plain"

    return metadata, ext, kind


def _pdf_page_info(file_bytes: bytes) -> Tuple[int, bool]:
    try:
        from pypdf import PdfReader

        reader = PdfReader(io.BytesIO(file_bytes))
        return len(reader.pages), bool(getattr(reader, "is_encrypted", False))
    except Exception:
        return 0, False


def _gemini_extract(
    file_bytes: bytes,
    mime_type: str,
    prompt: str = DEFAULT_SCREEN_PROMPT,
    source_label: str = "Gemini Vision",
) -> Tuple[Optional[str], str]:
    """Extract text with the Gemini SDK, then a direct REST fallback, then give up."""
    key = get_gemini_api_key()
    if not key:
        return None, "No Gemini API key configured; skipped Gemini extraction."
    model = os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite").strip() or "gemini-3.5-flash-lite"
    errors: List[str] = []
    lower_source = "vision" if mime_type.startswith("image/") else "text"

    try:
        from google import genai
        from google.genai import types

        client = genai.Client(api_key=key)
        response = client.models.generate_content(
            model=model,
            contents=[types.Part.from_bytes(data=file_bytes, mime_type=mime_type), prompt],
        )
        text = _normalize_text(getattr(response, "text", "") or "")
        if len(text) >= MIN_TEXT_CHARS:
            return text, f"Extracted resume text with {source_label} ({model})."
        errors.append("Gemini SDK returned no usable text")
    except Exception as exc:
        errors.append(f"Gemini SDK unavailable or failed ({type(exc).__name__})")

    # Direct REST fallback keeps extraction working if the optional SDK import/API changes.
    try:
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
        payload = {
            "contents": [
                {
                    "parts": [
                        {"text": prompt},
                        {
                            "inline_data": {
                                "mime_type": mime_type,
                                "data": base64.b64encode(file_bytes).decode("ascii"),
                            }
                        },
                    ]
                }
            ],
            "generationConfig": {"temperature": 0.0},
        }
        with httpx.Client(timeout=45.0) as client:
            response = client.post(url, params={"key": key}, json=payload)
            response.raise_for_status()
            data = response.json()
        text = _normalize_text(
            str(data["candidates"][0]["content"]["parts"][0].get("text", "")) if data.get("candidates") else ""
        )
        if len(text) >= MIN_TEXT_CHARS:
            return text, f"Extracted resume text with {source_label} REST ({model})."
        errors.append("Gemini REST returned no usable text")
    except Exception as exc:
        errors.append(f"Gemini REST failed ({type(exc).__name__}) [{lower_source}]")

    return None, "; ".join(errors)


def _extract_pdf_text(file_bytes: bytes) -> Tuple[Optional[str], str]:
    """Read selectable text from a multi-page PDF using pypdf."""
    try:
        from pypdf import PdfReader
    except ImportError:
        return None, "pypdf is not installed; skipped PDF text extraction."

    try:
        reader = PdfReader(io.BytesIO(file_bytes))
        if getattr(reader, "is_encrypted", False):
            try:
                reader.decrypt("")
            except Exception:
                return None, "The PDF is password protected; export an unlocked copy or paste the text."

        chunks: List[str] = []
        for page in reader.pages[:40]:
            try:
                chunks.append(page.extract_text() or "")
            except Exception:
                continue
        text = _normalize_text("\n".join(chunks))
        if len(text) >= MIN_TEXT_CHARS:
            return text, f"Extracted selectable text from a {len(reader.pages)}-page PDF with pypdf."
        return None, "PDF had no selectable text (likely a scan); trying Gemini vision / OCR."
    except Exception as exc:
        return None, f"Could not parse PDF with pypdf ({type(exc).__name__})."


def _xml_to_text(xml_bytes: bytes) -> str:
    """Flatten Word/WPS OOXML markup into readable text."""
    raw = xml_bytes.decode("utf-8", errors="ignore")
    raw = raw.replace("</w:p>", "\n").replace("</w:tr>", "\n").replace("</a:p>", "\n")
    raw = re.sub(r"<w:tab[^>]*/>", "\t", raw, flags=re.IGNORECASE)
    raw = re.sub(r"<(w|a):br[^>]*/>", "\n", raw, flags=re.IGNORECASE)
    text = re.sub(r"<[^>]+>", " ", raw)
    return _normalize_text(html.unescape(text))


def _extract_zip_document_text(file_bytes: bytes) -> Tuple[Optional[str], str]:
    """Extract text from .docx and OOXML-based WPS exports without python-docx."""
    try:
        with zipfile.ZipFile(io.BytesIO(file_bytes)) as archive:
            names = archive.namelist()
            candidates = [
                name
                for name in names
                if name in {"word/document.xml", "content.xml"}
                or re.match(r"word/(header|footer)\d*\.xml$", name)
                or re.match(r"word/footnotes\d*\.xml$", name)
            ]
            if not candidates:
                candidates = [name for name in names if name.endswith(".xml")][:4]
            chunks = [_xml_to_text(archive.read(name)) for name in candidates[:6]]
        text = _normalize_text("\n".join(chunk for chunk in chunks if chunk))
        if len(text) >= MIN_TEXT_CHARS:
            return text, "Extracted embedded XML text from the WPS/Word document."
        return None, "The document archive contained no readable text."
    except (zipfile.BadZipFile, KeyError, OSError):
        return None, "Not a readable OOXML archive."
    except Exception as exc:
        return None, f"Could not read the document archive ({type(exc).__name__})."


def _extract_rtf_text(file_bytes: bytes) -> str:
    raw = file_bytes.decode("utf-8", errors="ignore")
    raw = re.sub(r"\\'[0-9a-fA-F]{2}", " ", raw)
    raw = re.sub(r"\\u-?\d+\??", " ", raw)
    raw = re.sub(r"\\[a-zA-Z]+-?\d* ?", " ", raw)
    raw = raw.replace("{", " ").replace("}", " ")
    return _normalize_text(raw)


def _binary_text_runs(file_bytes: bytes) -> str:
    """Best-effort text recovery from legacy OLE .doc/.wps binaries.

    Legacy WPS/Word files interleave text with binary control structures. We
    decode both UTF-16LE and single-byte views, keep human-looking runs, and pick
    the richer result. When both are garbage we return little/no text and the
    caller guides the user to export a PDF or paste live data.
    """
    def clean(runs: List[str]) -> List[str]:
        cleaned: List[str] = []
        for run in runs:
            value = run.strip()
            if len(value) < 5 or not re.search(r"[A-Za-z]{2,}", value):
                continue
            letters = sum(ch.isalpha() or ch.isspace() for ch in value)
            if letters / max(1, len(value)) < 0.6:
                continue
            cleaned.append(re.sub(r"\s+", " ", value))
        return cleaned

    utf16_runs = clean(
        re.findall(r"[\x20-\x7E\u00A0-\u024F\u2010-\u203A]{5,}", file_bytes.decode("utf-16-le", errors="ignore"))
    )
    ascii_runs = clean(re.findall(r"[\x20-\x7E]{6,}", file_bytes.decode("latin-1", errors="ignore")))

    def letters(runs: List[str]) -> int:
        return sum(sum(ch.isalpha() for ch in run) for run in runs)

    best = utf16_runs if letters(utf16_runs) >= letters(ascii_runs) else ascii_runs
    seen: set[str] = set()
    ordered: List[str] = []
    for run in best:
        key = run.lower()
        if key in seen:
            continue
        seen.add(key)
        ordered.append(run)
    return _normalize_text("\n".join(ordered))


def _extract_document_text(file_bytes: bytes, ext: str) -> Tuple[Optional[str], str]:
    """Extract text from .wps/.doc/.docx/.xml/.rtf files, with graceful guidance."""
    # Some WPS Office exports are OOXML archives even when named .wps.
    if file_bytes[:4] == b"PK\x03\x04":
        text, note = _extract_zip_document_text(file_bytes)
        if text:
            return text, note

    if ext == "rtf":
        text = _extract_rtf_text(file_bytes)
        if len(text) >= MIN_TEXT_CHARS:
            return text, "Extracted text from the RTF document."
        return None, "The RTF document contained no readable text."

    if ext == "xml":
        text = _xml_to_text(file_bytes)
        if len(text) >= MIN_TEXT_CHARS:
            return text, "Extracted text from the XML document export."
        return None, "The XML document contained no readable text."

    text, note = _extract_zip_document_text(file_bytes)
    if text:
        return text, note

    recovered = _binary_text_runs(file_bytes)
    if len(recovered) >= MIN_TEXT_CHARS:
        return recovered, (
            f"Recovered readable text from the legacy .{ext} binary. "
            "Review the extracted preview for gaps before screening."
        )

    return None, (
        f"Could not read text from this .{ext} file. Export it as PDF or paste the resume "
        "into Live Data Input for precise screening."
    )


def _extract_text_document(file_bytes: bytes) -> Tuple[Optional[str], str]:
    try:
        text = _normalize_text(file_bytes.decode("utf-8", errors="ignore"))
    except Exception:
        text = _normalize_text(file_bytes.decode("latin-1", errors="ignore"))
    if len(text) >= MIN_TEXT_CHARS:
        return text, "Read the uploaded plain-text resume."
    return None, "The text file contained no readable text."


def _local_ocr_extract(image_bytes: bytes) -> Tuple[Optional[str], str]:
    try:
        import pytesseract

        with Image.open(io.BytesIO(image_bytes)) as img:
            normalized = ImageOps.exif_transpose(img).convert("RGB")
            # Keep OCR fast on large phone photos.
            if max(normalized.size) > 2400:
                normalized.thumbnail((2400, 2400))
            text = _normalize_text(pytesseract.image_to_string(normalized))
        if len(text) >= MIN_TEXT_CHARS:
            return text, "Extracted resume text with local Tesseract OCR."
        return None, "Local OCR returned too little text."
    except ImportError:
        return None, "pytesseract is not installed; skipped local OCR."
    except Exception as exc:
        return None, f"Local OCR unavailable or failed ({type(exc).__name__})."


def _resolve_domain(current_domain: Optional[str], role: RoleDefinition, filename: Optional[str]) -> str:
    haystack = " ".join(
        [
            (current_domain or "").lower(),
            role.domain_track.lower(),
            role.title.lower(),
            (filename or "").lower(),
        ]
    )
    if any(token in haystack for token in ("hardware", "embedded", "vlsi", "firmware", "iot", "robotic")):
        return "hardware"
    if any(token in haystack for token in ("civil", "bim", "construction", "structural", "site")):
        return "civil"
    if any(token in haystack for token in ("mechanical", "industrial", "cad", "simulation", "hvac")):
        return "mechanical"
    if any(token in haystack for token in ("business", "finance", "operations", "ops", "qa", "analyst")):
        return "business"
    return "software"


def _fallback_sample(domain: str) -> str:
    return _FALLBACK_SAMPLES.get(domain, _FALLBACK_SAMPLES["software"])


def _role_keywords(role: RoleDefinition) -> List[str]:
    ordered = sorted(role.requirements, key=lambda req: req.weight, reverse=True)
    keywords: List[str] = []
    seen = set()

    def add(value: str) -> None:
        cleaned = value.strip()
        key = cleaned.lower()
        if len(cleaned) < 2 or key in seen:
            return
        seen.add(key)
        keywords.append(cleaned)

    for req in ordered:
        add(_KEYWORD_DISPLAY.get(req.skill_id, req.skill_name))
        meta = SKILL_TAXONOMY.get(req.skill_id)
        if meta:
            for raw in list(meta.get("keywords", []))[:2]:
                add(str(raw))

    return keywords[:12]


def _split_sections(text: str) -> List[Tuple[str, str]]:
    headings = {
        "summary",
        "profile",
        "objective",
        "experience",
        "work experience",
        "professional experience",
        "projects",
        "skills",
        "technical skills",
        "education",
        "certifications",
    }
    section = "Experience"
    candidates: List[Tuple[str, str]] = []
    for raw in text.splitlines():
        line = raw.strip()
        if not line:
            continue
        normalized_heading = re.sub(r"[^a-z ]", "", line.lower()).strip()
        words = normalized_heading.split()
        if normalized_heading in headings or (line.isupper() and len(words) <= 4 and len(line) < 48):
            section = line.strip(" :").title()
            continue
        body = line.lstrip("•-*–— \t")
        if len(body) >= 24:
            candidates.append((section, body))
    if not candidates:
        for sentence in re.split(r"(?<=[.!?])\s+", text):
            cleaned = sentence.strip()
            if len(cleaned) >= 24:
                candidates.append(("Summary", cleaned))
    else:
        # OCR and edited previews often collapse bullets into one long paragraph.
        # Split long lines into sentences so each weak phrase can be diffed.
        seen = {body for _, body in candidates}
        for sentence in re.split(r"(?<=[.!?])\s+", text):
            cleaned = re.sub(r"\s+", " ", sentence).strip()
            if len(cleaned) >= 24 and cleaned not in seen:
                seen.add(cleaned)
                candidates.append(("Experience", cleaned))
                if len(candidates) >= 24:
                    break
    return candidates[:24]


def _curated_rule_for(line_lower: str, used_triggers: set) -> Optional[Tuple[Dict[str, object], str]]:
    for rule in _CURATED_RULES:
        for trigger in rule["triggers"]:  # type: ignore[union-attr]
            trigger_text = str(trigger)
            if trigger_text in line_lower and trigger_text not in used_triggers:
                return rule, trigger_text
    return None


def _suggestion_for_group(rule: Dict[str, object], group: str) -> str:
    by_group: Dict[str, str] = rule["by_group"]  # type: ignore[assignment]
    return by_group.get(group) or by_group.get("default") or ""


def _impact_reason(role: RoleDefinition, keywords: List[str], domain: str) -> str:
    keyword_text = ", ".join(keywords[:3]) if keywords else role.core_focus[0]
    return (
        f"Replaces legacy {_DOMAIN_LABELS.get(domain, 'domain')} duty language with "
        f"{role.short_title}-aligned evidence and injects ATS keywords: {keyword_text}."
    )


def _generic_rewrite(
    bullet: str,
    role: RoleDefinition,
    group: str,
    role_keywords: List[str],
) -> str:
    style = _ROLE_STYLE.get(group, _ROLE_STYLE["default"])
    rewrite = bullet.strip()
    for pattern, replacement in _WEAK_PATTERNS:
        if re.search(pattern, rewrite, flags=re.IGNORECASE):
            rewrite = re.sub(pattern, replacement, rewrite, count=1, flags=re.IGNORECASE)
            break
    else:
        rewrite = f"{style['verb']} {rewrite[0].lower() + rewrite[1:] if rewrite else rewrite}"

    rewrite = rewrite.rstrip(" .")
    if not any(keyword.lower() in rewrite.lower() for keyword in role_keywords[:2]):
        rewrite = f"{rewrite}, {style['tail']}"
    rewrite = rewrite[0].upper() + rewrite[1:] if rewrite else rewrite
    return f"{rewrite}."


def _build_word_changes(
    text: str,
    role: RoleDefinition,
    role_keywords: List[str],
    domain: str,
) -> Tuple[List[ResumeWordChange], List[str]]:
    group = _role_group(role.role_id)
    candidates = _split_sections(text)
    changes: List[ResumeWordChange] = []
    used_triggers: set = set()
    used_lines: set = set()

    for section, line in candidates:
        if len(changes) >= 8:
            break
        line_lower = line.lower()
        matched = _curated_rule_for(line_lower, used_triggers)
        if matched:
            rule, trigger = matched
            suggestion = _suggestion_for_group(rule, group)
            if suggestion:
                used_triggers.add(trigger)
                used_lines.add(line)
                original_variants = [term for term in rule["triggers"] if str(term) in line_lower]  # type: ignore[union-attr]
                original = max(original_variants, key=len) if original_variants else trigger
                added = [
                    keyword
                    for keyword in role_keywords
                    if keyword.lower() in suggestion.lower() and keyword.lower() not in original.lower()
                ][:3]
                if not added:
                    added = role_keywords[:2]
                changes.append(
                    ResumeWordChange(
                        change_id=f"curated-{len(changes)+1}",
                        original_phrase=original,
                        suggested_phrase=suggestion,
                        added_keywords=added,
                        impact_reason=_impact_reason(role, added, domain),
                        section=section,
                    )
                )

    # If curated rules matched fewer than three bullets, upgrade remaining weak lines.
    for section, line in candidates:
        if len(changes) >= 5:
            break
        if line in used_lines or len(line) < 28:
            continue
        if not re.search(
            r"\b(responsible for|helped|assisted|worked on|managed|used|wrote|supported|manual|basic|tested)\b",
            line,
            flags=re.IGNORECASE,
        ):
            continue
        suggestion = _generic_rewrite(line, role, group, role_keywords)
        added = [
            keyword
            for keyword in role_keywords
            if keyword.lower() in suggestion.lower() and keyword.lower() not in line.lower()
        ][:3]
        changes.append(
            ResumeWordChange(
                change_id=f"line-{len(changes)+1}",
                original_phrase=line,
                suggested_phrase=suggestion,
                added_keywords=added or role_keywords[:2],
                impact_reason=_impact_reason(role, added or role_keywords[:2], domain),
                section=section,
            )
        )
        used_lines.add(line)

    # Guarantee at least one actionable diff for any usable text.
    if not changes and candidates:
        section, line = candidates[0]
        suggestion = _generic_rewrite(line, role, group, role_keywords)
        changes.append(
            ResumeWordChange(
                change_id="line-1",
                original_phrase=line,
                suggested_phrase=suggestion,
                added_keywords=role_keywords[:3],
                impact_reason=_impact_reason(role, role_keywords[:3], domain),
                section=section,
            )
        )

    aggregated: List[str] = []
    for change in changes:
        for keyword in change.added_keywords:
            if keyword.lower() not in {item.lower() for item in aggregated}:
                aggregated.append(keyword)
    for keyword in role_keywords:
        if len(aggregated) >= 8:
            break
        if keyword.lower() not in {item.lower() for item in aggregated}:
            aggregated.append(keyword)
    return changes, aggregated[:8]


def _skill_topics(skill: SkillGapItem) -> List[str]:
    meta = SKILL_TAXONOMY.get(skill.skill_id, {})
    values = [str(skill.skill_name)]
    values.extend(str(item) for item in list(meta.get("keywords", []))[:4])
    values.extend(str(item) for item in list(meta.get("aliases", []))[:2])
    topics: List[str] = []
    seen = set()
    for value in values:
        key = value.lower().strip()
        if key and key not in seen:
            seen.add(key)
            topics.append(value.strip())
    return topics[:6]


def _to_prep_skill(skill: SkillGapItem) -> ResumePreparationSkill:
    return ResumePreparationSkill(
        skill_id=skill.skill_id,
        skill_name=skill.skill_name,
        category=skill.category,
        current_score=skill.current_score,
        target_score=skill.target_score,
        gap=skill.gap,
        est_hours=skill.est_hours,
        topics=_skill_topics(skill),
        deliverable=skill.milestone_project,
        resources=skill.resources[:3],
    )


def _build_preparation_roadmap(
    role: RoleDefinition,
    analysis,
    role_keywords: List[str],
) -> List[ResumePreparationPhase]:
    gaps = [gap for gap in analysis.skill_gaps if gap.gap > 0]
    transfer_ids = {bridge.skill_id for bridge in analysis.transferable_strengths}
    foundation = [gap for gap in gaps if gap.skill_id in transfer_ids][:3]
    for gap in gaps:
        if len(foundation) >= 3:
            break
        if gap not in foundation:
            foundation.append(gap)
    core = [gap for gap in gaps if gap not in foundation][:4]
    polish = [gap for gap in gaps if gap not in foundation and gap not in core][:3]

    phases: List[ResumePreparationPhase] = []
    week_counter = {"value": 0}

    def next_week() -> int:
        week_counter["value"] += 1
        return week_counter["value"]

    def make_phase(
        number: int,
        title: str,
        subtitle: str,
        items: List[SkillGapItem],
        integration: Tuple[str, List[str], str, float],
        fixed_weeks: Optional[List[Tuple[str, List[str], List[str], float, str]]] = None,
    ) -> ResumePreparationPhase:
        prep_skills = [_to_prep_skill(item) for item in items]
        weeks: List[ResumePreparationWeek] = []

        for item in prep_skills:
            topics = item.topics[:4]
            weeks.append(
                ResumePreparationWeek(
                    week_number=next_week(),
                    label=f"Week {week_counter['value']} · {item.skill_name}",
                    focus=f"Build {item.skill_name} evidence for {role.short_title}",
                    milestones=[
                        f"Study {', '.join(topics[:3]) or item.skill_name} and complete one guided exercise.",
                        f"Ship the checkpoint: {item.deliverable}",
                        "Capture 2 quantified resume bullets with tools and measurable outcomes.",
                    ],
                    topics=topics,
                    estimated_hours=item.est_hours,
                    deliverable=item.deliverable,
                )
            )

        if fixed_weeks:
            for label, milestones, topics, hours, deliverable in fixed_weeks:
                weeks.append(
                    ResumePreparationWeek(
                        week_number=next_week(),
                        label=f"Week {week_counter['value']} · {label}",
                        focus=label,
                        milestones=milestones,
                        topics=topics,
                        estimated_hours=hours,
                        deliverable=deliverable,
                    )
                )

        focus, milestones, deliverable, integration_hours = integration
        if not prep_skills:
            weeks.append(
                ResumePreparationWeek(
                    week_number=next_week(),
                    label=f"Week {week_counter['value']} · {focus}",
                    focus=focus,
                    milestones=milestones,
                    topics=role_keywords[:5],
                    estimated_hours=integration_hours,
                    deliverable=deliverable,
                )
            )

        total_hours = round(sum(week.estimated_hours for week in weeks), 1)
        mini_projects: List[str] = []
        for item in prep_skills:
            if item.deliverable and item.deliverable not in mini_projects:
                mini_projects.append(item.deliverable)
        if deliverable not in mini_projects:
            mini_projects.append(deliverable)

        return ResumePreparationPhase(
            phase_number=number,
            title=title,
            subtitle=subtitle,
            duration_weeks=len(weeks),
            weekly_hours=round(total_hours / max(1, len(weeks)), 1),
            total_hours=total_hours,
            expected_readiness_gain=round(sum(item.expected_readiness_lift for item in items), 1),
            skills=prep_skills,
            weeks=weeks,
            mini_projects=mini_projects[:4],
        )

    phases.append(
        make_phase(
            1,
            "Phase 1 · Foundation & Transferable Bridge",
            "Translate your existing domain evidence into target-role language while filling the highest-leverage fundamentals.",
            foundation,
            (
                "Bridge narrative & baseline artifact",
                [
                    "Write a transferable-skills story that connects current domain work to the target stack.",
                    "Publish one baseline artifact that uses the new tools end to end.",
                    f"Refresh the resume with {', '.join(role_keywords[:3])} and quantified outcomes.",
                ],
                f"One-page bridge narrative + baseline {role.short_title} artifact using {role_keywords[0] if role_keywords else role.core_focus[0]}.",
                3.0,
            ),
        )
    )

    phases.append(
        make_phase(
            2,
            "Phase 2 · Core Target-Role Stack & Hands-On Projects",
            "Build the mandatory role stack through tested, deployable projects that prove depth in interviews.",
            core,
            (
                "Ship the end-to-end portfolio project",
                [
                    "Build the target-role project with tests, README, and measurable results.",
                    "Add CI, failure handling, and a short architecture note.",
                    "Convert the project into 2 STAR interview stories and 3 resume bullets.",
                ],
                f"Ship a tested {role.short_title} portfolio project using {', '.join(role.core_focus[:3])}.",
                6.0,
            ),
        )
    )

    phases.append(
        make_phase(
            3,
            "Phase 3 · Interview Prep & Portfolio Proof",
            "Turn the new evidence into an interview-ready narrative, diagnostic proof, and targeted applications.",
            polish,
            (
                "Portfolio and application launch",
                [
                    "Re-run adaptive diagnostics on the top three gaps and record before/after readiness.",
                    "Polish the portfolio README, demo video, and quantified resume diff.",
                    "Apply to 10 aligned roles and log callbacks to tune the positioning.",
                ],
                "Interview-ready portfolio pack: revised resume, project demo, and 6 STAR stories.",
                6.0,
            ),
            fixed_weeks=[
                (
                    "STAR stories & role-keyword interview loops",
                    [
                        "Draft 6 STAR stories using the rewritten resume bullets.",
                        f"Practice explaining {', '.join(role_keywords[:3])} tradeoffs with concrete metrics.",
                    ],
                    role_keywords[:5],
                    4.0,
                    "STAR story bank with quantified outcomes.",
                ),
                (
                    "Mock interviews & diagnostic proof",
                    [
                        "Run 2 mock interviews and 3 adaptive diagnostics on the remaining gaps.",
                        "Record before/after readiness and fix the weakest explanatory answer.",
                    ],
                    ["mock interview", "adaptive diagnostics", "readiness evidence"],
                    4.0,
                    "Diagnostic evidence report with before/after readiness.",
                ),
                (
                    "Portfolio polish & targeted applications",
                    [
                        "Finalize the resume diff, portfolio README, and 90-second project demo.",
                        "Apply to 10 roles and track callbacks for keyword iterations.",
                    ],
                    ["portfolio", "resume", "job applications"],
                    3.0,
                    "Application tracker with 10 targeted submissions.",
                ),
            ],
        )
    )
    return phases


def _ingest_resume_text(
    file_bytes: Optional[bytes],
    mime_type: Optional[str],
    filename: Optional[str],
    live_resume_text: Optional[str],
    extracted_text_override: Optional[str],
    domain: str,
) -> Tuple[str, str, List[str], Dict[str, object], str]:
    """Resolve resume text from a file, live data, or an edited preview.

    Order of precedence: explicit edited preview → combined file + live data →
    live data only → file only → deterministic offline sample. Gemini is used
    when configured, with deterministic local extraction and a sample fallback.
    """
    notes: List[str] = []
    metadata: Dict[str, object] = {}
    ext = ""
    kind = ""
    override = _normalize_text(extracted_text_override or "")
    live = _normalize_text(live_resume_text or "")

    if file_bytes:
        metadata, ext, kind = inspect_resume_upload(file_bytes, filename, mime_type)

    if len(override) >= MIN_TEXT_CHARS:
        notes.append("Used the user-edited extracted text preview.")
        return override, "user_override", notes, metadata, "override"

    file_text: Optional[str] = None
    file_mode = ""

    if file_bytes:
        if kind == "image":
            file_text, note = _gemini_extract(
                file_bytes,
                str(metadata.get("mime_type") or "image/png"),
                source_label="Gemini Vision",
            )
            notes.append(note)
            if file_text:
                file_mode = "gemini_vision"
            else:
                file_text, note = _local_ocr_extract(file_bytes)
                notes.append(note)
                if file_text:
                    file_mode = "local_ocr"
        elif kind == "pdf":
            file_text, note = _extract_pdf_text(file_bytes)
            notes.append(note)
            if file_text:
                file_mode = "pdf_text"
            else:
                file_text, note = _gemini_extract(
                    file_bytes,
                    "application/pdf",
                    source_label="Gemini document reader",
                )
                notes.append(note)
                if file_text:
                    file_mode = "gemini_text"
        elif kind == "document":
            file_text, note = _extract_document_text(file_bytes, ext)
            notes.append(note)
            if file_text:
                file_mode = "document_text"
        elif kind == "text":
            if ext == "rtf":
                file_text = _extract_rtf_text(file_bytes)
                notes.append("Extracted text from the RTF document.")
                if file_text:
                    file_mode = "document_text"
            else:
                file_text, note = _extract_text_document(file_bytes)
                notes.append(note)
                if file_text:
                    file_mode = "document_text"

    if file_text and len(live) >= MIN_TEXT_CHARS:
        combined = _normalize_text(
            f"{file_text}\n\n--- LIVE RESUME DATA & NOTES ---\n{live}"
        )
        notes.append("Combined the uploaded file with your live resume data.")
        return combined, "combined", notes, metadata, "combined"

    if len(live) >= MIN_TEXT_CHARS:
        notes.append("Used the live resume data you entered (no file text required).")
        return live, "live_text", notes, metadata, "live_text"

    if file_text and len(file_text) >= MIN_TEXT_CHARS:
        return file_text, file_mode, notes, metadata, "file"

    if file_bytes:
        sample = _fallback_sample(domain)
        notes.append(
            f"Could not read text from the upload, so a structured "
            f"{_DOMAIN_LABELS.get(domain, 'domain')} resume sample is used. "
            "Edit the preview or paste Live Data Input for a precise screening."
        )
        return sample, "offline_fallback", notes, metadata, "file"

    raise ResumeUploadError(
        "Upload a resume file or paste at least 20 characters of live resume data to screen.",
        400,
    )


def _term_variants(skill_id: str) -> List[str]:
    """Return the display keyword plus aliases/keywords used for ATS matching."""
    meta = SKILL_TAXONOMY.get(skill_id, {})
    values: List[str] = [
        _KEYWORD_DISPLAY.get(skill_id, str(meta.get("name", skill_id))),
        str(meta.get("name", skill_id)),
    ]
    values.extend(str(item) for item in list(meta.get("aliases", []))[:6])
    values.extend(str(item) for item in list(meta.get("keywords", []))[:8])

    variants: List[str] = []
    seen: set[str] = set()
    for value in values:
        cleaned = value.strip()
        key = cleaned.lower()
        if len(cleaned) >= 2 and key not in seen:
            seen.add(key)
            variants.append(cleaned)
    return variants


def _term_present(term: str, lowered_text: str) -> bool:
    pattern = r"(?<![a-z0-9_])" + re.escape(term.lower().strip()) + r"(?![a-z0-9_])"
    return re.search(pattern, lowered_text) is not None


def _matched_terms(text: str, variants: List[str]) -> List[str]:
    lowered = text.lower()
    return [term for term in variants if _term_present(term, lowered)]


def _evidence_line_for_terms(text: str, terms: List[str]) -> str:
    for raw in text.splitlines():
        line = raw.strip().lstrip("•-*–— \t")
        if len(line) < 12:
            continue
        lowered = line.lower()
        if any(_term_present(term, lowered) for term in terms):
            return line[:280]
    return ""


def _job_description_keywords(job_description: Optional[str]) -> List[str]:
    """Map a pasted job description onto taxonomy vocabulary for ATS scoring."""
    jd = (job_description or "").strip()
    if len(jd) < 15:
        return []

    lowered = jd.lower()
    found: List[str] = []
    seen: set[str] = set()
    for skill_id, meta in SKILL_TAXONOMY.items():
        terms = [_KEYWORD_DISPLAY.get(skill_id, str(meta.get("name", skill_id)))]
        terms.extend(str(item) for item in list(meta.get("aliases", []))[:4])
        terms.extend(str(item) for item in list(meta.get("keywords", []))[:6])
        for term in terms:
            key = term.lower().strip()
            if len(key) < 2 or key in seen:
                continue
            if any(key in existing or existing in key for existing in seen):
                continue
            if _term_present(term, lowered):
                seen.add(key)
                found.append(term.strip())
        if len(found) >= 24:
            break
    return found[:24]


def _importance_for(weight: float, gap: float) -> str:
    if weight >= 0.85 or gap >= 35:
        return "Critical"
    if weight >= 0.7 or gap >= 20:
        return "High"
    if weight >= 0.5:
        return "Medium"
    return "Low"


def _build_screening_report(
    text: str,
    role: RoleDefinition,
    detected_skills: List[SkillScoreEntry],
    readiness: float,
    job_description: Optional[str],
) -> Tuple[float, float, List[str], List[str], List[ScreeningEvidenceItem], List[ScreeningKeywordGap], str]:
    """Deterministic role-aligned screening: ATS alignment, strengths, gaps, match score."""
    lowered = text.lower()
    skills_by_id = {skill.skill_id: skill for skill in detected_skills}

    weight_sum = 0.0
    weighted_coverage = 0.0
    matched_display: List[str] = []
    missing_display: List[str] = []
    requirement_rows: List[Tuple[object, List[str], float]] = []

    for req in sorted(role.requirements, key=lambda item: item.weight, reverse=True):
        variants = _term_variants(req.skill_id)
        matched = _matched_terms(text, variants)
        coverage = 0.0 if not matched else min(1.0, 0.55 + 0.12 * len(matched))
        weight_sum += req.weight
        weighted_coverage += req.weight * coverage
        display = _KEYWORD_DISPLAY.get(req.skill_id, req.skill_name)
        if matched:
            if display.lower() not in {item.lower() for item in matched_display}:
                matched_display.append(display)
        else:
            if display.lower() not in {item.lower() for item in missing_display}:
                missing_display.append(display)
        requirement_rows.append((req, matched, coverage))

    role_ats = 100.0 * weighted_coverage / max(weight_sum, 1e-9)

    jd_terms = _job_description_keywords(job_description)
    if jd_terms:
        jd_matched = [term for term in jd_terms if _term_present(term, lowered)]
        jd_ats = 100.0 * len(jd_matched) / max(1, len(jd_terms))
        ats_score = round(0.78 * role_ats + 0.22 * jd_ats, 1)
        missing_display.extend(
            term for term in jd_terms if term not in jd_matched and term.lower() not in lowered
        )
    else:
        ats_score = round(role_ats, 1)

    # ---- Matched strengths with exact resume evidence ----
    strengths: List[ScreeningEvidenceItem] = []
    for req, matched, _coverage in requirement_rows:
        if not matched:
            continue
        entry = skills_by_id.get(req.skill_id)
        evidence = ""
        if entry and entry.evidence_snippets:
            evidence = entry.evidence_snippets[0]
        if not evidence:
            evidence = _evidence_line_for_terms(text, matched)
        if not evidence:
            evidence = f"Resume references {', '.join(matched[:3])}."
        current = entry.score if entry else 45.0
        relevance = round(
            min(1.0, 0.35 + 0.16 * len(matched) + 0.45 * (current / 100.0)),
            2,
        )
        strengths.append(
            ScreeningEvidenceItem(
                skill_id=req.skill_id,
                skill_name=req.skill_name,
                category=req.category,
                weight=req.weight,
                current_score=current,
                relevance=relevance,
                matched_terms=matched[:5],
                evidence=evidence[:320],
            )
        )
    strengths.sort(key=lambda item: item.weight * item.relevance, reverse=True)
    strengths = strengths[:8]

    # ---- Missing keywords & gaps ranked by hiring impact ----
    gaps: List[ScreeningKeywordGap] = []
    for req, matched, coverage in requirement_rows:
        entry = skills_by_id.get(req.skill_id)
        current = entry.score if entry else 0.0
        if coverage >= 0.85 and current >= req.target_score:
            continue
        gap = round(max(0.0, req.target_score - current), 1)
        display = _KEYWORD_DISPLAY.get(req.skill_id, req.skill_name)
        meta = SKILL_TAXONOMY.get(req.skill_id, {})
        suggested = str(meta.get("milestone_project") or "").strip() or (
            f"Add a quantified bullet demonstrating {req.skill_name}."
        )
        if matched:
            detail = (
                f"is under-evidenced (resume strength {round(current)}% vs "
                f"{round(req.target_score)}% target)"
            )
        else:
            detail = "is missing from your resume evidence"
        impact = (
            f"{display} carries a {round(req.weight * 100)}% requirement weight for "
            f"{role.short_title} and {detail}."
        )
        importance = _importance_for(req.weight, gap)
        rank = req.weight * max(20.0, gap + (0.0 if matched else 30.0))
        gaps.append(
            ScreeningKeywordGap(
                keyword=display,
                skill_id=req.skill_id,
                skill_name=req.skill_name,
                weight=req.weight,
                importance=importance,  # type: ignore[arg-type]
                gap=gap,
                hiring_impact=impact,
                suggested_evidence=suggested,
            )
        )
    gaps.sort(key=lambda item: (item.weight * max(20.0, item.gap), item.weight), reverse=True)
    gaps = gaps[:8]

    # ---- Blended 0–100 role match: readiness + ATS + evidence quality ----
    evidence_quality = (
        sum(item.relevance for item in strengths) / len(strengths) if strengths else 0.0
    )
    readiness_component = 0.50 * readiness
    ats_component = 0.30 * ats_score
    evidence_component = 0.20 * evidence_quality * 100.0
    role_match = round(min(99.5, max(0.0, readiness_component + ats_component + evidence_component)), 1)

    if role_match >= 80:
        verdict = "Strong fit — ready to apply with minor keyword polish."
    elif role_match >= 65:
        verdict = "Good fit — close the highlighted gaps to clear ATS filters."
    elif role_match >= 45:
        verdict = "Emerging fit — build targeted evidence for the critical keywords."
    else:
        verdict = "Early pivot — prioritize the Phase 1 bridge and core fundamentals."

    screening_summary = (
        f"Role Match {role_match}% · ATS Keyword Alignment {ats_score}% for {role.title}. "
        f"{len(strengths)} relevant strengths matched and {len(gaps)} gap(s) prioritized. {verdict}"
    )
    return (
        role_match,
        ats_score,
        matched_display[:12],
        missing_display[:12],
        strengths,
        gaps,
        screening_summary,
    )


def screen_resume(
    file_bytes: Optional[bytes],
    mime_type: Optional[str],
    filename: Optional[str],
    target_role: RoleId,
    current_domain: Optional[str] = None,
    extracted_text_override: Optional[str] = None,
    live_resume_text: Optional[str] = None,
    target_job_description: Optional[str] = None,
) -> ResumeOptimizerResponse:
    """Screen a resume from a PDF/image/WPS file, live text, or both against a role."""
    role = ROLE_MATRIX[target_role]
    domain = _resolve_domain(current_domain, role, filename)

    text, extraction_mode, notes, file_metadata, input_mode = _ingest_resume_text(
        file_bytes=file_bytes,
        mime_type=mime_type,
        filename=filename,
        live_resume_text=live_resume_text,
        extracted_text_override=extracted_text_override,
        domain=domain,
    )

    text = _normalize_text(text)
    if len(text) < MIN_TEXT_CHARS:
        raise ResumeUploadError(
            "Resume text is too short to screen. Provide at least 20 characters or edit the preview.",
            400,
        )

    job_description = _normalize_text(target_job_description or "")
    if job_description:
        file_metadata["target_job_description_chars"] = len(job_description)
        file_metadata["target_job_keywords"] = _job_description_keywords(job_description)

    detected_skills, engine_mode, skill_notes = extract_skills_from_text(
        text, use_semantic_model=False
    )
    analysis = build_full_analysis(
        skills=detected_skills,
        target_role=target_role,
        profile_label=f"Resume Candidate ({role.short_title})",
        engine_mode=f"resume_screening+{engine_mode}",
        extraction_notes=" ".join(notes + [skill_notes]),
    )

    role_keywords = _role_keywords(role)
    word_changes, role_keywords_added = _build_word_changes(text, role, role_keywords, domain)
    preparation_roadmap = _build_preparation_roadmap(role, analysis, role_keywords)

    positive_gaps = [gap for gap in analysis.skill_gaps if gap.gap > 0]
    if positive_gaps:
        lift_pool = sum(gap.expected_readiness_lift for gap in positive_gaps[:3])
        keyword_factor = min(1.0, 0.28 + 0.07 * len(word_changes) + 0.025 * len(role_keywords_added))
        readiness_boost = round(min(18.0, max(1.5, lift_pool * keyword_factor)), 1)
    else:
        readiness_boost = 0.0
    projected_readiness = round(min(99.9, analysis.readiness_percent + readiness_boost), 1)

    (
        role_match_score,
        ats_keyword_score,
        ats_keywords_matched,
        ats_keywords_missing,
        matched_strengths,
        missing_keywords,
        screening_summary,
    ) = _build_screening_report(
        text=text,
        role=role,
        detected_skills=detected_skills,
        readiness=analysis.readiness_percent,
        job_description=job_description or None,
    )

    summary = (
        f"Screened your resume against {role.title}: Role Match {role_match_score}% and "
        f"ATS alignment {ats_keyword_score}%. Rewrote {len(word_changes)} weak phrases and "
        f"injected {len(role_keywords_added)} target-role keywords. "
        f"Estimated readiness lift: +{readiness_boost}% "
        f"({analysis.readiness_percent}% → {projected_readiness}%)."
    )

    image_metadata = dict(file_metadata) if file_metadata.get("kind") == "image" else {}

    return ResumeOptimizerResponse(
        target_role=role,
        current_domain=current_domain or domain,
        extracted_text=text,
        extraction_mode=extraction_mode,  # type: ignore[arg-type]
        extraction_notes=" ".join(note for note in notes if note).strip(),
        image_metadata=image_metadata,
        file_metadata=file_metadata,
        input_mode=input_mode,  # type: ignore[arg-type]
        detected_skills=detected_skills,
        readiness_before=analysis.readiness_percent,
        readiness_tier=analysis.readiness_tier,
        projected_readiness_after=projected_readiness,
        readiness_boost_estimate=readiness_boost,
        skills_at_target=analysis.skills_at_target,
        total_required_skills=analysis.total_required_skills,
        total_gap_hours=analysis.total_est_hours,
        top_gaps=[gap.skill_name for gap in positive_gaps[:5]],
        word_changes=word_changes,
        role_keywords_added=role_keywords_added,
        optimization_summary=summary,
        preparation_roadmap=preparation_roadmap,
        role_match_score=role_match_score,
        ats_keyword_score=ats_keyword_score,
        ats_keywords_matched=ats_keywords_matched,
        ats_keywords_missing=ats_keywords_missing,
        matched_strengths=matched_strengths,
        missing_keywords=missing_keywords,
        screening_summary=screening_summary,
        engine_mode=f"resume_screening+{engine_mode}",
        generated_at=datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC"),
    )


def optimize_resume(
    image_bytes: Optional[bytes],
    mime_type: Optional[str],
    filename: Optional[str],
    target_role: RoleId,
    current_domain: Optional[str] = None,
    extracted_text_override: Optional[str] = None,
) -> ResumeOptimizerResponse:
    """Backward-compatible alias: screen a single uploaded file (image/PDF/WPS)."""
    return screen_resume(
        file_bytes=image_bytes,
        mime_type=mime_type,
        filename=filename,
        target_role=target_role,
        current_domain=current_domain,
        extracted_text_override=extracted_text_override,
    )

