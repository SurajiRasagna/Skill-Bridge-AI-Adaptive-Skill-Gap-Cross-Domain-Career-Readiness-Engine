"""CRUD + validation service for multi-user SkillBridge profiles.

All user-specific state (skills, diagnostics, readiness history, resume
screening) is stored on the owning ``User`` row (or its resume children), so no
two profiles ever share an analysis object.
"""

from __future__ import annotations

import json
import os
import re
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Dict, Iterable, List, Optional

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.data.taxonomy import ROLE_MATRIX
from app.database import SessionLocal
from app.db_models import AppState, ResumeDocument, User

EMAIL_RE = re.compile(r"^[^\s@]+@[^\s@]+\.[^\s@]{2,}$")
MAX_SKILLS = 60
MAX_SKILL_LEN = 80

LEGACY_MIRROR_PATH = Path(__file__).resolve().parents[2] / "data" / "user_profiles.json"
ACTIVE_USER_STATE_KEY = "active_user_id"

PROFILE_FIELDS = (
    "full_name",
    "email",
    "phone",
    "education",
    "college",
    "current_role",
    "target_role",
    "years_experience",
    "current_skills",
    "career_domain",
    "transition_details",
    "initials",
    "is_demo",
)


class UserServiceError(Exception):
    """Base error carrying the HTTP status the API layer should return."""

    def __init__(self, message: str, status_code: int = 400) -> None:
        super().__init__(message)
        self.message = message
        self.status_code = status_code


class UserNotFoundError(UserServiceError):
    def __init__(self, user_id: str) -> None:
        super().__init__(f"User profile '{user_id}' was not found.", status_code=404)


class DuplicateEmailError(UserServiceError):
    def __init__(self, email: str) -> None:
        super().__init__(f"A profile already exists for {email}.", status_code=409)


# ---------------------------------------------------------------------------
# Formatting / normalization helpers
# ---------------------------------------------------------------------------
def normalize_email(email: Optional[str]) -> str:
    return (email or "").strip().lower()


def derive_initials(name: str, email: str = "") -> str:
    parts = [part for part in re.split(r"\s+", (name or "").strip()) if part]
    if parts:
        if len(parts) == 1:
            return parts[0][:2].upper()
        return f"{parts[0][0]}{parts[-1][0]}".upper()
    local = normalize_email(email).split("@")[0]
    local = re.sub(r"[^a-z0-9]", "", local)
    return (local[:2] or "SB").upper()


def normalize_skills(raw: Iterable[object] | None) -> List[str]:
    if raw is None:
        return []
    if isinstance(raw, str):
        raw = re.split(r"[,;\n]+", raw)
    cleaned: List[str] = []
    seen = set()
    for item in raw:
        text = str(item or "").strip()
        if not text:
            continue
        text = text[:MAX_SKILL_LEN]
        key = text.lower()
        if key in seen:
            continue
        seen.add(key)
        cleaned.append(text)
        if len(cleaned) >= MAX_SKILLS:
            break
    return cleaned


def iso(value: Optional[datetime]) -> str:
    if value is None:
        return ""
    if value.tzinfo is None:
        value = value.replace(tzinfo=timezone.utc)
    return value.astimezone(timezone.utc).isoformat()


def _clean_text(value: Optional[object], max_len: int) -> Optional[str]:
    if value is None:
        return None
    text = str(value).strip()
    if not text:
        return None
    return text[:max_len]


def _require_text(value: Optional[object], label: str, max_len: int) -> str:
    text = _clean_text(value, max_len)
    if not text:
        raise UserServiceError(f"{label} is required.", status_code=422)
    return text


def _validate_role(role: Optional[str]) -> str:
    role_id = (role or "").strip() or "ai_ml_engineer"
    if role_id not in ROLE_MATRIX:
        raise UserServiceError(
            f"Unknown target role '{role_id}'. Choose one of: {', '.join(sorted(ROLE_MATRIX))}.",
            status_code=422,
        )
    return role_id


def _validate_years(value: object) -> float:
    try:
        years = float(value if value is not None else 0)
    except (TypeError, ValueError) as exc:
        raise UserServiceError("Years of experience must be a number.", status_code=422) from exc
    if years < 0 or years > 60:
        raise UserServiceError("Years of experience must be between 0 and 60.", status_code=422)
    return round(years, 1)


def _validate_email(email: Optional[str]) -> str:
    normalized = normalize_email(email)
    if not normalized or not EMAIL_RE.match(normalized):
        raise UserServiceError("A valid email address is required.", status_code=422)
    return normalized


def _workspace_payload(raw: Optional[dict]) -> dict:
    return dict(raw) if isinstance(raw, dict) else {}


# ---------------------------------------------------------------------------
# Serialization
# ---------------------------------------------------------------------------
def serialize_user(user: User) -> Dict[str, object]:
    workspace = dict(user.workspace or {})
    return {
        "id": user.id,
        "full_name": user.full_name,
        "name": user.full_name,
        "email": user.email,
        "phone": user.phone,
        "education": user.education,
        "college": user.college,
        "current_role": user.current_role,
        "target_role": user.target_role,
        "years_experience": user.years_experience,
        "current_skills": list(user.current_skills or []),
        "career_domain": user.career_domain,
        "transition_details": user.transition_details,
        "initials": user.initials,
        "is_demo": bool(user.is_demo),
        "workspace": workspace,
        "created_at": iso(user.created_at),
        "updated_at": iso(user.updated_at),
    }


def serialize_legacy_profile(user: User) -> Dict[str, object]:
    """The workspace-shaped profile previously mirrored into JSON."""
    workspace = dict(user.workspace or {})
    return {
        "name": user.full_name,
        "fullName": user.full_name,
        "email": user.email,
        "phone": user.phone,
        "education": user.education,
        "college": user.college,
        "currentRole": user.current_role,
        "targetRole": user.target_role,
        "yearsExperience": user.years_experience,
        "currentSkills": list(user.current_skills or []),
        "careerDomain": user.career_domain,
        "transitionDetails": user.transition_details,
        "initials": user.initials,
        "demo": bool(user.is_demo),
        "updatedAt": iso(user.updated_at),
        **workspace,
    }


def serialize_legacy_record(user: User) -> Dict[str, object]:
    return {
        "id": user.id,
        "email": user.email,
        "profile": serialize_legacy_profile(user),
        "updated_at": iso(user.updated_at),
    }


def serialize_resume_summary(resume: ResumeDocument) -> Dict[str, object]:
    screening = resume.screening or {}
    return {
        "id": resume.id,
        "user_id": resume.user_id,
        "filename": resume.filename,
        "mime_type": resume.mime_type,
        "size_bytes": resume.size_bytes,
        "target_role": resume.target_role,
        "is_active": bool(resume.is_active),
        "uploaded_at": iso(resume.created_at),
        "extraction_mode": screening.get("extraction_mode"),
        "role_match_score": screening.get("role_match_score"),
        "ats_keyword_score": screening.get("ats_keyword_score"),
    }


# ---------------------------------------------------------------------------
# CRUD
# ---------------------------------------------------------------------------
def list_users(db: Session) -> List[User]:
    return list(db.scalars(select(User).order_by(User.is_demo.desc(), User.full_name.asc())))


def get_user(db: Session, user_id: str) -> User:
    user = db.get(User, (user_id or "").strip())
    if user is None and user_id:
        # Accept an email in place of an id so legacy callers keep working.
        user = db.scalar(select(User).where(User.email == normalize_email(user_id)))
    if user is None:
        raise UserNotFoundError(user_id)
    return user


def get_user_by_email(db: Session, email: str) -> Optional[User]:
    return db.scalar(select(User).where(User.email == normalize_email(email)))


def create_user(db: Session, payload: Dict[str, object]) -> User:
    email = _validate_email(payload.get("email"))
    if get_user_by_email(db, email):
        raise DuplicateEmailError(email)

    full_name = _require_text(payload.get("full_name") or payload.get("name"), "Full name", 120)
    current_role = _require_text(payload.get("current_role"), "Current role", 120)
    target_role = _validate_role(payload.get("target_role"))

    user = User(
        id=str(uuid.uuid4()),
        email=email,
        full_name=full_name,
        phone=_clean_text(payload.get("phone"), 40),
        education=_clean_text(payload.get("education"), 160),
        college=_clean_text(payload.get("college"), 160),
        current_role=current_role,
        target_role=target_role,
        years_experience=_validate_years(payload.get("years_experience")),
        current_skills=normalize_skills(payload.get("current_skills")),
        career_domain=_clean_text(payload.get("career_domain"), 120),
        transition_details=_clean_text(payload.get("transition_details"), 4000),
        initials=(_clean_text(payload.get("initials"), 4) or derive_initials(full_name, email)).upper(),
        is_demo=bool(payload.get("is_demo")),
        workspace=_workspace_payload(payload.get("workspace")),
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


def update_user(db: Session, user_id: str, payload: Dict[str, object]) -> User:
    user = get_user(db, user_id)

    if "email" in payload:
        email = _validate_email(payload.get("email"))
        existing = get_user_by_email(db, email)
        if existing is not None and existing.id != user.id:
            raise DuplicateEmailError(email)
        user.email = email

    if "full_name" in payload or "name" in payload:
        user.full_name = _require_text(payload.get("full_name") or payload.get("name"), "Full name", 120)
    if "phone" in payload:
        user.phone = _clean_text(payload.get("phone"), 40)
    if "education" in payload:
        user.education = _clean_text(payload.get("education"), 160)
    if "college" in payload:
        user.college = _clean_text(payload.get("college"), 160)
    if "current_role" in payload:
        user.current_role = _require_text(payload.get("current_role"), "Current role", 120)
    if "target_role" in payload:
        user.target_role = _validate_role(payload.get("target_role"))
    if "years_experience" in payload:
        user.years_experience = _validate_years(payload.get("years_experience"))
    if "current_skills" in payload:
        user.current_skills = normalize_skills(payload.get("current_skills"))
    if "career_domain" in payload:
        user.career_domain = _clean_text(payload.get("career_domain"), 120)
    if "transition_details" in payload:
        user.transition_details = _clean_text(payload.get("transition_details"), 4000)
    if "initials" in payload:
        user.initials = (
            _clean_text(payload.get("initials"), 4) or derive_initials(user.full_name, user.email)
        ).upper()
    if "is_demo" in payload:
        user.is_demo = bool(payload.get("is_demo"))
    if "workspace" in payload:
        merged = dict(user.workspace or {})
        merged.update(_workspace_payload(payload.get("workspace")))
        user.workspace = merged
    if "workspace_replace" in payload:
        user.workspace = _workspace_payload(payload.get("workspace_replace"))

    db.add(user)
    db.commit()
    db.refresh(user)
    return user


def delete_user(db: Session, user_id: str) -> None:
    user = get_user(db, user_id)
    db.delete(user)
    if get_active_user_id(db) == user.id:
        state = db.get(AppState, ACTIVE_USER_STATE_KEY)
        if state is not None:
            state.value = ""
            db.add(state)
    db.commit()


# ---------------------------------------------------------------------------
# Active-profile switching
# ---------------------------------------------------------------------------
def get_active_user_id(db: Session) -> Optional[str]:
    state = db.get(AppState, ACTIVE_USER_STATE_KEY)
    return state.value if state and state.value else None


def set_active_user(db: Session, user_id: str) -> User:
    user = get_user(db, user_id)
    state = db.get(AppState, ACTIVE_USER_STATE_KEY)
    if state is None:
        state = AppState(key=ACTIVE_USER_STATE_KEY, value=user.id)
    else:
        state.value = user.id
    db.add(state)
    db.commit()
    db.refresh(user)
    return user


# ---------------------------------------------------------------------------
# Resumes
# ---------------------------------------------------------------------------
def save_resume_document(
    db: Session,
    user_id: str,
    *,
    filename: Optional[str],
    mime_type: Optional[str],
    size_bytes: int,
    extracted_text: str,
    screening: dict,
    target_role: Optional[str] = None,
) -> ResumeDocument:
    user = get_user(db, user_id)

    for existing in user.resumes:
        existing.is_active = False
        db.add(existing)

    resume = ResumeDocument(
        id=str(uuid.uuid4()),
        user_id=user.id,
        filename=filename,
        mime_type=mime_type,
        size_bytes=max(0, int(size_bytes or 0)),
        extracted_text=extracted_text or "",
        screening=screening or {},
        target_role=target_role,
        is_active=True,
    )
    db.add(resume)

    workspace = dict(user.workspace or {})
    workspace["lastResume"] = {
        "id": resume.id,
        "filename": resume.filename,
        "targetRole": target_role,
        "uploadedAt": iso(resume.created_at or datetime.now(timezone.utc)),
    }
    user.workspace = workspace
    db.add(user)
    db.commit()
    db.refresh(resume)
    return resume


def list_resume_documents(db: Session, user_id: str) -> List[ResumeDocument]:
    user = get_user(db, user_id)
    return list(user.resumes)


def delete_resume_document(db: Session, user_id: str, resume_id: str) -> None:
    user = get_user(db, user_id)
    resume = next((item for item in user.resumes if item.id == resume_id), None)
    if resume is None:
        raise UserServiceError("Resume document was not found for this user.", status_code=404)
    was_active = resume.is_active
    db.delete(resume)
    if was_active:
        workspace = dict(user.workspace or {})
        workspace.pop("lastResume", None)
        user.workspace = workspace
        db.add(user)
    db.commit()


def delete_all_resumes(db: Session, user_id: str) -> int:
    user = get_user(db, user_id)
    count = len(user.resumes)
    for resume in list(user.resumes):
        db.delete(resume)
    workspace = dict(user.workspace or {})
    workspace.pop("lastResume", None)
    workspace["resumeOptimizer"] = None
    user.workspace = workspace
    db.add(user)
    db.commit()
    return count


# ---------------------------------------------------------------------------
# Legacy sync + migration
# ---------------------------------------------------------------------------
def _payload_from_profile(profile: Dict[str, object], email: str) -> Dict[str, object]:
    """Translate the old browser profile dict into user columns + workspace."""
    workspace = profile.get("workspace") if isinstance(profile.get("workspace"), dict) else {}

    # Older mirrors stored workspace keys directly on the profile object.
    if not workspace:
        workspace = {
            key: profile.get(key)
            for key in (
                "skills",
                "diagnosticHistory",
                "readinessHistory",
                "resumeOptimizer",
                "rawText",
                "profileLabel",
                "personaId",
                "activePersonaId",
                "readiness",
                "targetRole",
            )
            if key in profile
        }

    name = profile.get("fullName") or profile.get("name") or email.split("@")[0]
    return {
        "email": email,
        "full_name": name,
        "phone": profile.get("phone"),
        "education": profile.get("education"),
        "college": profile.get("college"),
        "current_role": profile.get("currentRole") or "Career Explorer",
        "target_role": profile.get("targetRole") or "ai_ml_engineer",
        "years_experience": profile.get("yearsExperience") or 0,
        "current_skills": profile.get("currentSkills") or [],
        "career_domain": profile.get("careerDomain"),
        "transition_details": profile.get("transitionDetails"),
        "initials": profile.get("initials"),
        "is_demo": bool(profile.get("demo")) or email.endswith("@skillbridge.demo"),
        "workspace": workspace,
    }


def sync_profile(db: Session, email: str, profile: Dict[str, object]) -> User:
    """Upsert one profile from the browser mirror endpoint."""
    normalized = _validate_email(email)
    payload = _payload_from_profile(profile or {}, normalized)
    existing = get_user_by_email(db, normalized)

    if existing is None:
        return create_user(db, payload)

    update_payload = {
        key: value
        for key, value in payload.items()
        if key not in {"email", "workspace"} and value not in (None, "")
    }
    # Preserve explicit zeros / empty skill lists rather than dropping them.
    if "years_experience" in payload:
        update_payload["years_experience"] = payload["years_experience"]
    if "current_skills" in payload:
        update_payload["current_skills"] = payload["current_skills"]
    if payload.get("workspace"):
        merged = dict(existing.workspace or {})
        merged.update(payload["workspace"])
        update_payload["workspace"] = merged
    return update_user(db, existing.id, update_payload)


def migrate_legacy_json_mirror() -> int:
    """Import users from the old ``data/user_profiles.json`` mirror once."""
    if os.getenv("SKILLBRIDGE_MIGRATE_JSON", "true").lower() == "false":
        return 0
    if not LEGACY_MIRROR_PATH.exists():
        return 0
    try:
        raw = json.loads(LEGACY_MIRROR_PATH.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return 0
    if not isinstance(raw, dict):
        return 0

    imported = 0
    db = SessionLocal()
    try:
        for email, record in raw.items():
            if not isinstance(record, dict):
                continue
            profile = record.get("profile") if isinstance(record.get("profile"), dict) else {}
            if not isinstance(profile, dict):
                continue
            normalized = normalize_email(email)
            if not normalized or get_user_by_email(db, normalized):
                continue
            try:
                sync_profile(db, normalized, profile)
                imported += 1
            except UserServiceError:
                continue
    finally:
        db.close()
    return imported
