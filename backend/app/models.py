"""Pydantic data contracts for SkillBridge AI."""

from __future__ import annotations

from typing import Dict, List, Literal, Optional
from pydantic import BaseModel, Field


RoleId = Literal[
    "ai_ml_engineer",
    "fullstack_dev",
    "data_analyst",
    "cloud_backend_engineer",
    "backend_distributed",
    "python_backend_dev",
    "product_data_engineer",
    "sdet_automation",
    "bim_construction_tech",
    "simulation_devops",
    "edge_software_dev",
]


class SkillScoreEntry(BaseModel):
    """Canonical skill score state passed across analysis, diagnostics, and pivot endpoints."""

    skill_id: str
    skill_name: str
    category: str
    score: float = Field(ge=0.0, le=100.0)
    confidence: float = Field(default=0.7, ge=0.0, le=1.0)
    evidence_snippets: List[str] = Field(default_factory=list)
    source: Literal["extracted", "diagnostic", "manual", "inferred"] = "extracted"


class PersonaPreset(BaseModel):
    """One-click demo persona profile."""

    id: str
    name: str
    headline: str
    experience_level: str
    current_role: str
    recommended_target_role: RoleId
    bio: str
    highlights: List[str]
    raw_text: str


class RoleSkillRequirement(BaseModel):
    """Weighted skill requirement for a target engineering role."""

    skill_id: str
    skill_name: str
    category: str
    weight: float = Field(ge=0.0, le=1.0)
    target_score: float = Field(ge=1.0, le=100.0)
    hours_per_10_gap: float = Field(gt=0.0)


class TransferableSkillBridge(BaseModel):
    """Cross-domain skill that transfers into a target role."""

    skill_id: str
    skill_name: str
    current_score: float = Field(ge=0.0, le=100.0)
    bridge_label: str
    rationale: str


class RoleDefinition(BaseModel):
    """Target role specification, grouped by destination domain track."""

    role_id: RoleId
    title: str
    short_title: str
    domain_track: str = "Software Engineering"
    tagline: str
    description: str
    core_focus: List[str]
    requirements: List[RoleSkillRequirement]


class SkillGapItem(BaseModel):
    """ROI-ranked skill gap row for a specific role."""

    skill_id: str
    skill_name: str
    category: str
    current_score: float = Field(ge=0.0, le=100.0)
    target_score: float = Field(ge=1.0, le=100.0)
    gap: float = Field(ge=0.0, le=100.0)
    weight: float = Field(ge=0.0, le=1.0)
    hours_per_10_gap: float = Field(gt=0.0)
    est_hours: float = Field(ge=0.0)
    expected_readiness_lift: float = Field(ge=0.0)
    roi_priority: float = Field(ge=0.0)
    priority_tier: Literal["High ROI", "Core Blocker", "Polish", "Target Met"]
    evidence_snippets: List[str] = Field(default_factory=list)
    resources: List[Dict[str, str]] = Field(default_factory=list)
    milestone_project: str


class RoadmapPhase(BaseModel):
    """Sequenced learning sprint grouped by ROI priority."""

    phase_number: int
    title: str
    subtitle: str
    total_hours: float
    expected_readiness_gain: float
    skills: List[SkillGapItem]


class RoleReadinessSummary(BaseModel):
    """Cross-role readiness summary used in the Career Pivot Simulator."""

    role_id: RoleId
    title: str
    short_title: str
    domain_track: str = "Software Engineering"
    tagline: str
    readiness_percent: float = Field(ge=0.0, le=100.0)
    readiness_tier: str
    skills_at_target: int
    total_required_skills: int
    total_est_hours: float
    top_strengths: List[str]
    transferable_strengths: List[TransferableSkillBridge] = Field(default_factory=list)
    top_gaps: List[str]
    highest_roi_skill: Optional[str] = None
    highest_roi_lift: float = 0.0


class ProfileIngestRequest(BaseModel):
    """Request to parse a persona or custom resume/project text against a target role."""

    raw_text: Optional[str] = Field(default=None, max_length=20000)
    persona_id: Optional[str] = None
    target_role: RoleId = "ai_ml_engineer"
    use_semantic_model: bool = True


class ProfileAnalysisResponse(BaseModel):
    """Full profile ingestion, skill matrix, ROI roadmap, and pivot overview."""

    persona_id: Optional[str] = None
    profile_label: str
    target_role: RoleDefinition
    readiness_percent: float = Field(ge=0.0, le=100.0)
    readiness_tier: str
    skills_at_target: int
    total_required_skills: int
    total_est_hours: float
    extracted_skills: List[SkillScoreEntry]
    skill_gaps: List[SkillGapItem]
    roadmap_phases: List[RoadmapPhase]
    pivot_comparisons: List[RoleReadinessSummary]
    transferable_strengths: List[TransferableSkillBridge] = Field(default_factory=list)
    engine_mode: str
    extraction_notes: str


class RecalculateRequest(BaseModel):
    """Recalculate role readiness and ROI roadmap from current skill state."""

    skills: List[SkillScoreEntry]
    target_role: RoleId = "ai_ml_engineer"
    profile_label: str = "Active Profile"
    persona_id: Optional[str] = None


class DiagnosticQuestionRequest(BaseModel):
    """Request a targeted adaptive diagnostic question for a selected skill."""

    skill_id: str
    current_score: float = Field(default=0.0, ge=0.0, le=100.0)
    exclude_question_ids: List[str] = Field(default_factory=list)


class DiagnosticQuestion(BaseModel):
    """Adaptive diagnostic prompt calibrated to current mastery."""

    question_id: str
    skill_id: str
    skill_name: str
    difficulty: Literal["foundational", "intermediate", "advanced"]
    difficulty_rating: float
    prompt: str
    focus_concepts: List[str]
    rubric_hints: List[str]
    generated_by: str


class DiagnosticEvaluateRequest(BaseModel):
    """Evaluate a user's diagnostic response and update skill mastery + readiness."""

    skill_id: str
    question_id: str
    answer_text: str = Field(min_length=1, max_length=8000)
    current_skills: List[SkillScoreEntry]
    target_role: RoleId = "ai_ml_engineer"
    profile_label: str = "Active Profile"
    persona_id: Optional[str] = None


class RubricMetric(BaseModel):
    """Individual scoring dimension inside a diagnostic evaluation."""

    name: str
    score: float = Field(ge=0.0, le=1.0)
    detail: str


class DiagnosticEvaluateResponse(BaseModel):
    """Evaluation result with Elo/Bayesian mastery update and before/after readiness deltas."""

    question_id: str
    skill_id: str
    skill_name: str
    answer_score: float = Field(ge=0.0, le=1.0)
    rubric_breakdown: List[RubricMetric]
    feedback: str
    matched_concepts: List[str]
    missed_concepts: List[str]
    previous_score: float
    new_score: float
    skill_delta: float
    previous_readiness: float
    new_readiness: float
    readiness_delta: float
    graded_by: str
    updated_analysis: ProfileAnalysisResponse


class PivotCompareRequest(BaseModel):
    """Compare readiness across all target roles given current skills."""

    skills: List[SkillScoreEntry]


class ExportPlanRequest(BaseModel):
    """Export personalized career plan in Markdown and structured JSON."""

    profile_label: str = "SkillBridge Candidate"
    target_role: RoleId = "ai_ml_engineer"
    skills: List[SkillScoreEntry]
    diagnostic_history: List[Dict[str, object]] = Field(default_factory=list)


class ExportPlanResponse(BaseModel):
    """Generated Markdown and JSON export payloads."""

    filename_base: str
    markdown: str
    json_payload: Dict[str, object]


class UserProfileSyncRequest(BaseModel):
    """Best-effort mirror of a browser user profile into the backend JSON store."""

    email: str = Field(min_length=3, max_length=320)
    profile: Dict[str, object] = Field(default_factory=dict)


class UserProfileRecord(BaseModel):
    """Stored multi-user profile envelope."""

    email: str
    profile: Dict[str, object]
    updated_at: str


class UserProfileListResponse(BaseModel):
    """All mirrored user profiles plus the persistence mode."""

    storage: str
    users: List[UserProfileRecord]


class ResumeWordChange(BaseModel):
    """One role-aligned before/after resume phrase rewrite."""

    change_id: str
    original_phrase: str
    suggested_phrase: str
    added_keywords: List[str] = Field(default_factory=list)
    impact_reason: str
    section: str = "Experience"


class ResumePreparationSkill(BaseModel):
    """Skill-focused preparation block inside a resume roadmap phase."""

    skill_id: str
    skill_name: str
    category: str
    current_score: float = Field(ge=0.0, le=100.0)
    target_score: float = Field(ge=1.0, le=100.0)
    gap: float = Field(ge=0.0, le=100.0)
    est_hours: float = Field(ge=0.0)
    topics: List[str] = Field(default_factory=list)
    deliverable: str
    resources: List[Dict[str, str]] = Field(default_factory=list)


class ResumePreparationWeek(BaseModel):
    """A weekly milestone inside a preparation phase."""

    week_number: int
    label: str
    focus: str
    milestones: List[str] = Field(default_factory=list)
    topics: List[str] = Field(default_factory=list)
    estimated_hours: float = Field(ge=0.0)
    deliverable: str


class ScreeningEvidenceItem(BaseModel):
    """A concrete resume line/project that proves fit for the target role."""

    skill_id: str
    skill_name: str
    category: str
    weight: float = Field(ge=0.0, le=1.0)
    current_score: float = Field(ge=0.0, le=100.0)
    relevance: float = Field(ge=0.0, le=1.0)
    matched_terms: List[str] = Field(default_factory=list)
    evidence: str


class ScreeningKeywordGap(BaseModel):
    """A missing critical role keyword or skill gap ranked by hiring impact."""

    keyword: str
    skill_id: str
    skill_name: str
    weight: float = Field(ge=0.0, le=1.0)
    importance: Literal["Critical", "High", "Medium", "Low"]
    gap: float = Field(ge=0.0, le=100.0)
    hiring_impact: str
    suggested_evidence: str


class ResumePreparationPhase(BaseModel):
    """One of the three guided resume-preparation phases."""

    phase_number: int
    title: str
    subtitle: str
    duration_weeks: int = Field(ge=1)
    weekly_hours: float = Field(ge=0.0)
    total_hours: float = Field(ge=0.0)
    expected_readiness_gain: float = Field(ge=0.0)
    skills: List[ResumePreparationSkill] = Field(default_factory=list)
    weeks: List[ResumePreparationWeek] = Field(default_factory=list)
    mini_projects: List[str] = Field(default_factory=list)


class ResumeOptimizerResponse(BaseModel):
    """Resume screening, extraction, role-aligned rewrites, and prep roadmap."""

    target_role: RoleDefinition
    current_domain: Optional[str] = None
    extracted_text: str
    extraction_mode: Literal[
        "gemini_vision",
        "gemini_text",
        "pdf_text",
        "document_text",
        "local_ocr",
        "offline_fallback",
        "live_text",
        "user_override",
        "combined",
    ]
    extraction_notes: str
    image_metadata: Dict[str, object] = Field(default_factory=dict)
    file_metadata: Dict[str, object] = Field(default_factory=dict)
    input_mode: Literal["file", "live_text", "combined", "override"] = "file"
    detected_skills: List[SkillScoreEntry]
    readiness_before: float = Field(ge=0.0, le=100.0)
    readiness_tier: str
    projected_readiness_after: float = Field(ge=0.0, le=100.0)
    readiness_boost_estimate: float = Field(ge=0.0)
    skills_at_target: int = 0
    total_required_skills: int = 0
    total_gap_hours: float = Field(ge=0.0)
    top_gaps: List[str] = Field(default_factory=list)
    word_changes: List[ResumeWordChange]
    role_keywords_added: List[str]
    optimization_summary: str
    preparation_roadmap: List[ResumePreparationPhase]
    # Role screening dashboard fields
    role_match_score: float = Field(default=0.0, ge=0.0, le=100.0)
    ats_keyword_score: float = Field(default=0.0, ge=0.0, le=100.0)
    ats_keywords_matched: List[str] = Field(default_factory=list)
    ats_keywords_missing: List[str] = Field(default_factory=list)
    matched_strengths: List[ScreeningEvidenceItem] = Field(default_factory=list)
    missing_keywords: List[ScreeningKeywordGap] = Field(default_factory=list)
    screening_summary: str = ""
    engine_mode: str
    generated_at: str
