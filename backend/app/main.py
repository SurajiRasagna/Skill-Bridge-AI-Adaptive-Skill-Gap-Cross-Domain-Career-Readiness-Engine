"""FastAPI application entrypoint for SkillBridge AI."""

from __future__ import annotations

import os
import re
import sys
from pathlib import Path
from typing import Dict, List

from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")

from fastapi import Depends, FastAPI, File, Form, HTTPException, UploadFile  # noqa: E402
from fastapi.middleware.cors import CORSMiddleware  # noqa: E402
from sqlalchemy.orm import Session  # noqa: E402

from app.config import MAX_RESUME_UPLOAD_MB  # noqa: E402
from app.data.diagnostics_bank import DIAGNOSTIC_BANK  # noqa: E402
from app.data.taxonomy import DEMO_PERSONAS, ROLE_MATRIX, SKILL_TAXONOMY  # noqa: E402
from app.database import DATABASE_URL, get_db, init_db, safe_database_label  # noqa: E402
from app.models import (  # noqa: E402
    DiagnosticEvaluateRequest,
    DiagnosticEvaluateResponse,
    DiagnosticQuestion,
    DiagnosticQuestionRequest,
    ExportPlanRequest,
    ExportPlanResponse,
    PersonaPreset,
    PivotCompareRequest,
    ProfileAnalysisResponse,
    ProfileIngestRequest,
    RecalculateRequest,
    ResumeDocumentListResponse,
    ResumeDocumentSummary,
    ResumeOptimizerResponse,
    RoleDefinition,
    RoleReadinessSummary,
    UserProfileCreate,
    UserProfileDetail,
    UserProfileListResponse,
    UserProfileRecord,
    UserProfileSwitchResponse,
    UserProfileUpdate,
    UserProfileSyncRequest,
    UserWorkspaceUpdate,
)

from app.services.diagnostic_engine import evaluate_diagnostic_submission, select_diagnostic_question  # noqa: E402
from app.services.export_service import generate_career_plan_export  # noqa: E402
from app.services.nlp_engine import extract_skills_from_text  # noqa: E402
from app.services.resume_optimizer import ResumeUploadError, screen_resume  # noqa: E402
from app.services.roadmap_engine import build_full_analysis, compare_roles_for_skills  # noqa: E402
from app.services.user_service import (  # noqa: E402
    UserServiceError,
    create_user,
    delete_all_resumes,
    delete_resume_document,
    delete_user,
    get_active_user_id,
    get_user,
    list_resume_documents,
    list_users,
    save_resume_document,
    serialize_legacy_profile,
    serialize_legacy_record,
    serialize_resume_summary,
    serialize_user,
    set_active_user,
    sync_profile,
    update_user,
)

app = FastAPI(
    title="SkillBridge AI API",
    description="Real-Time Skill-Gap & Adaptive Career Readiness Engine",
    version="1.0.0",
)

# Create the SQLite schema and import any legacy JSON mirror on startup.
init_db()

def _split_origins(raw: str) -> List[str]:
    return [item.strip().rstrip("/") for item in (raw or "").split(",") if item.strip()]


# Public production frontend origins that are always trusted. FRONTEND_ORIGIN
# can add more origins (comma-separated) without accidentally breaking the
# deployed Vercel app when the dashboard variable is unset.
DEFAULT_PUBLIC_FRONTEND_ORIGINS = {
    "https://skill-bridge-ai-adaptive-skill-gap.vercel.app",
}

raw_environment = (os.getenv("ENVIRONMENT") or os.getenv("APP_ENV") or "").strip().lower()
if raw_environment:
    environment = raw_environment
else:
    # Render injects these variables into deployed services. Treat them as
    # production by default so localhost origins stay blocked even when the
    # ENVIRONMENT dashboard variable has not been configured yet.
    on_render = any(
        os.getenv(name)
        for name in ("RENDER", "RENDER_SERVICE_ID", "RENDER_EXTERNAL_HOSTNAME", "RENDER_EXTERNAL_URL")
    )
    environment = "production" if on_render else "development"
is_production = environment in {"production", "prod"}
configured_origins = _split_origins(os.getenv("FRONTEND_ORIGIN", ""))
if is_production:
    # Production allows explicitly configured public origins plus the current
    # stable Vercel production alias. Localhost remains blocked in production.
    allowed_origins = sorted(set(configured_origins) | DEFAULT_PUBLIC_FRONTEND_ORIGINS)
    allow_origin_regex = None
else:
    dev_origins = {
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "http://localhost:4173",
        "http://127.0.0.1:4173",
    }
    allowed_origins = sorted(set(configured_origins) | dev_origins | DEFAULT_PUBLIC_FRONTEND_ORIGINS)
    allow_origin_regex = r"http://(localhost|127\.0\.0\.1):\d+"

if is_production and not configured_origins:
    print(
        "WARNING: FRONTEND_ORIGIN is not configured in production; "
        "using the built-in Vercel origin allowlist.",
        file=sys.stderr,
    )

app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_origin_regex=allow_origin_regex,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/api/health")
def health_check() -> Dict[str, object]:
    """Liveness and engine readiness probe."""
    return {
        "status": "ok",
        "service": "skillbridge-ai-backend",
        "skills_count": len(SKILL_TAXONOMY),
        "roles_count": len(ROLE_MATRIX),
        "personas_count": len(DEMO_PERSONAS),
        "domain_tracks_count": len({role.domain_track for role in ROLE_MATRIX.values()}),
        "domain_tracks": sorted({role.domain_track for role in ROLE_MATRIX.values()}),
        "diagnostics_count": sum(len(items) for items in DIAGNOSTIC_BANK.values()),
        "semantic_model_enabled": os.getenv("ENABLE_SENTENCE_TRANSFORMERS", "false").lower() == "true",
        "llm_configured": bool(os.getenv("GEMINI_API_KEY") or os.getenv("OPENAI_API_KEY")),
        "resume_upload_max_mb": MAX_RESUME_UPLOAD_MB,
    }


def _persona_key(value: str) -> str:
    """Collapse a free-form persona reference into a comparable key."""
    return re.sub(r"[^a-z0-9]+", "_", (value or "").strip().lower()).strip("_")


def resolve_persona(persona_ref: str) -> PersonaPreset | None:
    """Resolve an exact id, a case/spacing variant, a full name, or a unique short alias.

    Accepts "maya_ml_pivot", "Maya ML Pivot", "maya", or "Maya Lin" so demo links and
    hand-written API calls do not fail on a cosmetic mismatch.
    """
    key = _persona_key(persona_ref)
    if not key:
        return None

    by_id = {persona.id: persona for persona in DEMO_PERSONAS}
    if key in by_id:
        return by_id[key]

    for persona in DEMO_PERSONAS:
        if _persona_key(persona.name) == key:
            return persona

    # Unique first-token ("maya"), prefix ("devon_front"), or embedded token ("civil") match.
    candidates = {
        persona.id: persona
        for persona in DEMO_PERSONAS
        if persona.id.startswith(f"{key}_") or key in persona.id.split("_")
    }
    return next(iter(candidates.values())) if len(candidates) == 1 else None


def _persona_not_found(persona_ref: str) -> HTTPException:
    valid_ids = ", ".join(persona.id for persona in DEMO_PERSONAS)
    return HTTPException(
        status_code=404,
        detail=(
            f"Persona '{persona_ref}' not found. Use one of: {valid_ids}. "
            "Alternatively pass raw_text to analyze a custom profile."
        ),
    )


@app.get("/api/personas", response_model=List[PersonaPreset])
def list_personas() -> List[PersonaPreset]:
    """Return 1-click demo personas."""
    return DEMO_PERSONAS


@app.get("/api/roles", response_model=List[RoleDefinition])
def list_roles() -> List[RoleDefinition]:
    """Return all weighted target role matrices."""
    return list(ROLE_MATRIX.values())


@app.get("/api/taxonomy")
def list_taxonomy() -> List[Dict[str, object]]:
    """Return the canonical skill taxonomy metadata."""
    return [
        {
            "skill_id": sid,
            "name": meta["name"],
            "category": meta["category"],
            "base_hours_per_10_gap": meta["base_hours_per_10_gap"],
        }
        for sid, meta in SKILL_TAXONOMY.items()
    ]


@app.post("/api/profile/ingest", response_model=ProfileAnalysisResponse)
def ingest_profile(request: ProfileIngestRequest) -> ProfileAnalysisResponse:
    """Ingest a demo persona or custom resume/project text and compute full ROI analysis."""
    text = (request.raw_text or "").strip()
    profile_label = "Custom Candidate Profile"
    persona_id: str | None = None

    if request.persona_id:
        persona = resolve_persona(request.persona_id)
        if persona is None:
            # A custom profile still works; only fail when there is no text to analyze.
            if not text:
                raise _persona_not_found(request.persona_id)
        else:
            persona_id = persona.id
            if not text:
                text = persona.raw_text
            profile_label = f"{persona.name} ({persona.current_role})"

    if len(text) < 20:
        raise HTTPException(
            status_code=400,
            detail="Please provide at least 20 characters of resume or project text, or choose a demo persona.",
        )

    extracted_skills, engine_mode, notes = extract_skills_from_text(
        text, use_semantic_model=request.use_semantic_model
    )
    return build_full_analysis(
        skills=extracted_skills,
        target_role=request.target_role,
        profile_label=profile_label,
        persona_id=persona_id,
        engine_mode=engine_mode,
        extraction_notes=notes,
    )


@app.post("/api/roadmap/recalculate", response_model=ProfileAnalysisResponse)
def recalculate_roadmap(request: RecalculateRequest) -> ProfileAnalysisResponse:
    """Instantly recalculate readiness and ROI roadmap when pivoting roles or preserving diagnostic gains."""
    return build_full_analysis(
        skills=request.skills,
        target_role=request.target_role,
        profile_label=request.profile_label,
        persona_id=request.persona_id,
    )


@app.post("/api/diagnostics/question", response_model=DiagnosticQuestion)
def get_diagnostic_question(request: DiagnosticQuestionRequest) -> DiagnosticQuestion:
    """Generate a targeted adaptive diagnostic question for a selected skill."""
    try:
        return select_diagnostic_question(
            skill_id=request.skill_id,
            current_score=request.current_score,
            exclude_question_ids=request.exclude_question_ids,
        )
    except KeyError as exc:
        detail = exc.args[0] if exc.args else str(exc)
        raise HTTPException(status_code=404, detail=str(detail)) from exc


@app.post("/api/diagnostics/evaluate", response_model=DiagnosticEvaluateResponse)
def evaluate_diagnostic(request: DiagnosticEvaluateRequest) -> DiagnosticEvaluateResponse:
    """Evaluate a diagnostic response, update mastery via Elo/Bayesian update, and return readiness deltas."""
    try:
        return evaluate_diagnostic_submission(request)
    except KeyError as exc:
        detail = exc.args[0] if exc.args else str(exc)
        raise HTTPException(status_code=404, detail=str(detail)) from exc


@app.post("/api/pivot/compare", response_model=List[RoleReadinessSummary])
def compare_pivots(request: PivotCompareRequest) -> List[RoleReadinessSummary]:
    """Compare readiness across all target roles side-by-side."""
    return compare_roles_for_skills(request.skills)


@app.post("/api/export/plan", response_model=ExportPlanResponse)
def export_plan(request: ExportPlanRequest) -> ExportPlanResponse:
    """Generate downloadable Markdown and JSON action plans."""
    return generate_career_plan_export(request)


@app.post("/api/resume/screen", response_model=ResumeOptimizerResponse)
@app.post("/api/resume/optimize-image", response_model=ResumeOptimizerResponse)
async def screen_resume_upload(
    file: UploadFile | None = File(default=None),
    target_role: str = Form(default="ai_ml_engineer"),
    current_domain: str | None = Form(default=None),
    extracted_text_override: str | None = Form(default=None),
    live_resume_text: str | None = Form(default=None),
    target_job_description: str | None = Form(default=None),
    user_id: str | None = Form(default=None),
    db: Session = Depends(get_db),
) -> ResumeOptimizerResponse:
    """Screen a resume against a target role.

    Accepts PDF, JPG/PNG/WEBP/BMP, WPS Office (.wps/.doc/.docx), or TXT files up
    to 25 MB, plus optional live resume text and a custom job description. Works
    with Gemini configured or fully offline via deterministic extraction/fallback.
    """
    role_key = (target_role or "ai_ml_engineer").strip()
    if role_key not in ROLE_MATRIX:
        raise HTTPException(status_code=422, detail=f"Unknown target role '{role_key}'.")

    file_bytes: bytes | None = None
    mime_type: str | None = None
    filename: str | None = None
    if file is not None:
        file_bytes = await file.read()
        if not file_bytes:
            raise HTTPException(status_code=400, detail="The uploaded resume file is empty.")
        mime_type = file.content_type or None
        filename = file.filename

    try:
        result = screen_resume(
            file_bytes=file_bytes,
            mime_type=mime_type,
            filename=filename,
            target_role=role_key,  # type: ignore[arg-type]
            current_domain=current_domain,
            extracted_text_override=extracted_text_override,
            live_resume_text=live_resume_text,
            target_job_description=target_job_description,
        )
    except ResumeUploadError as exc:
        raise HTTPException(status_code=exc.status_code, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    # Associate the screening artifact with the selected profile when supplied.
    if user_id:
        try:
            resume = save_resume_document(
                db,
                user_id,
                filename=filename,
                mime_type=mime_type,
                size_bytes=len(file_bytes or b"") or len((result.extracted_text or "").encode("utf-8")),
                extracted_text=result.extracted_text or "",
                screening=result.model_dump(mode="json"),
                target_role=role_key,
            )
            result.resume_id = resume.id
        except UserServiceError as exc:
            raise HTTPException(status_code=exc.status_code, detail=exc.message) from exc

    return result


def _to_legacy_record(user) -> UserProfileRecord:
    data = serialize_user(user)
    return UserProfileRecord(
        id=data["id"],
        email=data["email"],
        name=data["full_name"],
        full_name=data["full_name"],
        phone=data["phone"],
        education=data["education"],
        college=data["college"],
        current_role=data["current_role"],
        target_role=data["target_role"],
        years_experience=data["years_experience"],
        current_skills=data["current_skills"],
        career_domain=data["career_domain"],
        transition_details=data["transition_details"],
        initials=data["initials"],
        is_demo=data["is_demo"],
        workspace=data["workspace"],
        profile=serialize_legacy_profile(user),
        updated_at=data["updated_at"],
        created_at=data["created_at"],
    )


@app.get("/api/users", response_model=UserProfileListResponse)
def list_user_profiles(db: Session = Depends(get_db)) -> UserProfileListResponse:
    """List every stored profile with its isolated workspace."""
    users = list_users(db)
    return UserProfileListResponse(
        storage=safe_database_label(DATABASE_URL),
        users=[_to_legacy_record(user) for user in users],
        active_user_id=get_active_user_id(db),
        count=len(users),
    )


@app.post("/api/users", response_model=UserProfileDetail, status_code=201)
def create_user_profile(
    request: UserProfileCreate, db: Session = Depends(get_db)
) -> UserProfileDetail:
    """Create a custom career profile with validated personal information."""
    try:
        user = create_user(db, request.model_dump())
    except UserServiceError as exc:
        raise HTTPException(status_code=exc.status_code, detail=exc.message) from exc
    return serialize_user(user)


@app.post("/api/users/sync", response_model=UserProfileRecord)
def sync_user_profile(
    request: UserProfileSyncRequest, db: Session = Depends(get_db)
) -> UserProfileRecord:
    """Upsert one browser profile into the database (legacy-compatible endpoint)."""
    try:
        user = sync_profile(db, request.email, request.profile)
    except UserServiceError as exc:
        raise HTTPException(status_code=exc.status_code, detail=exc.message) from exc
    return _to_legacy_record(user)


@app.post("/api/users/{user_id}/switch", response_model=UserProfileSwitchResponse)
def switch_user_profile(
    user_id: str, db: Session = Depends(get_db)
) -> UserProfileSwitchResponse:
    """Mark a profile as globally active and return its full state."""
    try:
        user = set_active_user(db, user_id)
    except UserServiceError as exc:
        raise HTTPException(status_code=exc.status_code, detail=exc.message) from exc
    return UserProfileSwitchResponse(active_user_id=user.id, user=serialize_user(user))


@app.get("/api/users/{user_id}/resumes", response_model=ResumeDocumentListResponse)
def list_user_resumes(
    user_id: str, db: Session = Depends(get_db)
) -> ResumeDocumentListResponse:
    """List the resume artifacts owned by one profile."""
    try:
        user = get_user(db, user_id)
    except UserServiceError as exc:
        raise HTTPException(status_code=exc.status_code, detail=exc.message) from exc
    documents = list_resume_documents(db, user.id)
    return ResumeDocumentListResponse(
        user_id=user.id,
        resumes=[ResumeDocumentSummary(**serialize_resume_summary(doc)) for doc in documents],
    )


@app.delete("/api/users/{user_id}/resumes/{resume_id}")
def delete_user_resume(
    user_id: str, resume_id: str, db: Session = Depends(get_db)
) -> Dict[str, object]:
    """Delete one specific resume belonging to a profile."""
    try:
        delete_resume_document(db, user_id, resume_id)
    except UserServiceError as exc:
        raise HTTPException(status_code=exc.status_code, detail=exc.message) from exc
    return {"deleted": True, "user_id": user_id, "resume_id": resume_id}


@app.delete("/api/users/{user_id}/resume")
def delete_active_user_resume(
    user_id: str, db: Session = Depends(get_db)
) -> Dict[str, object]:
    """Remove all resumes for a profile and clear its saved screening state."""
    try:
        count = delete_all_resumes(db, user_id)
    except UserServiceError as exc:
        raise HTTPException(status_code=exc.status_code, detail=exc.message) from exc
    return {"deleted": count, "user_id": user_id}


@app.put("/api/users/{user_id}/workspace", response_model=UserProfileDetail)
def update_user_workspace(
    user_id: str, request: UserWorkspaceUpdate, db: Session = Depends(get_db)
) -> UserProfileDetail:
    """Merge a workspace snapshot (skills, diagnostics, readiness, resume)."""
    try:
        user = update_user(db, user_id, {"workspace": request.workspace})
    except UserServiceError as exc:
        raise HTTPException(status_code=exc.status_code, detail=exc.message) from exc
    return serialize_user(user)


@app.put("/api/users/{user_id}", response_model=UserProfileDetail)
def update_user_profile(
    user_id: str, request: UserProfileUpdate, db: Session = Depends(get_db)
) -> UserProfileDetail:
    """Update any subset of a profile's personal information or workspace."""
    try:
        user = update_user(db, user_id, request.model_dump(exclude_unset=True))
    except UserServiceError as exc:
        raise HTTPException(status_code=exc.status_code, detail=exc.message) from exc
    return serialize_user(user)


@app.get("/api/users/{user_id}", response_model=UserProfileDetail)
def get_user_profile(user_id: str, db: Session = Depends(get_db)) -> UserProfileDetail:
    """Fetch one profile by id (or email) with its complete workspace."""
    try:
        user = get_user(db, user_id)
    except UserServiceError as exc:
        raise HTTPException(status_code=exc.status_code, detail=exc.message) from exc
    return serialize_user(user)


@app.delete("/api/users/{user_id}")
def delete_user_profile(
    user_id: str, db: Session = Depends(get_db)
) -> Dict[str, object]:
    """Delete a profile and every user-specific record owned by it."""
    try:
        delete_user(db, user_id)
    except UserServiceError as exc:
        raise HTTPException(status_code=exc.status_code, detail=exc.message) from exc
    return {"deleted": True, "user_id": user_id}
