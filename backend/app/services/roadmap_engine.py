"""Weighted Role Matrix, ROI Skill-Gap Engine, and Career Pivot Simulator."""

from __future__ import annotations

from typing import Dict, List, Tuple

from app.data.taxonomy import ROLE_MATRIX, SKILL_TAXONOMY, TRANSFERABLE_BRIDGES
from app.models import (
    ProfileAnalysisResponse,
    RoadmapPhase,
    RoleDefinition,
    RoleId,
    RoleReadinessSummary,
    SkillGapItem,
    SkillScoreEntry,
    TransferableSkillBridge,
)


def classify_readiness_tier(readiness: float) -> str:
    """Map readiness percentage to an intuitive career readiness stage."""
    if readiness >= 85.0:
        return "Interview-Ready"
    if readiness >= 70.0:
        return "Near-Ready"
    if readiness >= 50.0:
        return "Bridging Gaps"
    return "Foundation Building"


def compute_role_readiness_and_gaps(
    skills: List[SkillScoreEntry],
    role_id: RoleId,
) -> Tuple[RoleDefinition, float, int, float, List[SkillGapItem]]:
    """
    Compute weighted Role Readiness % and ROI-ranked SkillGapItem rows.

    Readiness % = 100 * sum(weight * min(current, target) / target) / sum(weight)
    ROI Priority = (gap * weight) / max(1, est_hours)
    """
    role = ROLE_MATRIX[role_id]
    skill_map: Dict[str, SkillScoreEntry] = {s.skill_id: s for s in skills}

    total_weight = sum(req.weight for req in role.requirements) or 1.0
    weighted_completion = 0.0
    skills_at_target = 0
    raw_gaps: List[SkillGapItem] = []

    for req in role.requirements:
        entry = skill_map.get(req.skill_id)
        current = float(entry.score) if entry else 0.0
        snippets = entry.evidence_snippets if entry else []
        tax_meta = SKILL_TAXONOMY[req.skill_id]

        ratio = min(current, req.target_score) / req.target_score
        weighted_completion += req.weight * ratio

        gap = round(max(0.0, req.target_score - current), 1)
        if gap == 0.0:
            skills_at_target += 1
            est_hours = 0.0
            expected_lift = 0.0
            roi_priority = 0.0
        else:
            est_hours = round((gap / 10.0) * req.hours_per_10_gap, 1)
            expected_lift = round(100.0 * (req.weight * (gap / req.target_score)) / total_weight, 2)
            roi_priority = round((gap * req.weight) / max(1.0, est_hours), 3)

        raw_gaps.append(
            SkillGapItem(
                skill_id=req.skill_id,
                skill_name=req.skill_name,
                category=req.category,
                current_score=round(current, 1),
                target_score=req.target_score,
                gap=gap,
                weight=req.weight,
                hours_per_10_gap=req.hours_per_10_gap,
                est_hours=est_hours,
                expected_readiness_lift=expected_lift,
                roi_priority=roi_priority,
                priority_tier="Target Met",
                evidence_snippets=snippets,
                resources=tax_meta["resources"],  # type: ignore[arg-type]
                milestone_project=str(tax_meta["milestone_project"]),
            )
        )

    readiness_percent = round(min(100.0, max(0.0, 100.0 * weighted_completion / total_weight)), 1)

    # Sort positive gaps by ROI priority descending, then expected_readiness_lift descending; met skills at end
    positive_gaps = sorted(
        [g for g in raw_gaps if g.gap > 0],
        key=lambda g: (g.roi_priority, g.expected_readiness_lift),
        reverse=True,
    )
    met_skills = sorted([g for g in raw_gaps if g.gap == 0], key=lambda g: g.weight, reverse=True)

    for idx, item in enumerate(positive_gaps):
        if idx < 3 and item.roi_priority >= 0.8:
            item.priority_tier = "High ROI"
        elif item.weight >= 0.80 and item.gap >= 18.0:
            item.priority_tier = "Core Blocker"
        else:
            item.priority_tier = "Polish"

    ordered_gaps = positive_gaps + met_skills
    total_est_hours = round(sum(item.est_hours for item in positive_gaps), 1)
    return role, readiness_percent, skills_at_target, total_est_hours, ordered_gaps


def compute_transferable_strengths(
    skills: List[SkillScoreEntry],
    role_id: RoleId,
    threshold: float = 32.0,
    limit: int = 3,
) -> List[TransferableSkillBridge]:
    """Surface cross-domain skills that bridge into the target role, even when not a direct requirement."""
    skill_map: Dict[str, SkillScoreEntry] = {s.skill_id: s for s in skills}
    bridges: List[TransferableSkillBridge] = []
    for spec in TRANSFERABLE_BRIDGES.get(str(role_id), []):
        entry = skill_map.get(str(spec["skill_id"]))
        if entry is None or float(entry.score) < threshold:
            continue
        bridges.append(
            TransferableSkillBridge(
                skill_id=entry.skill_id,
                skill_name=entry.skill_name,
                current_score=round(float(entry.score), 1),
                bridge_label=str(spec["bridge_label"]),
                rationale=str(spec["rationale"]),
            )
        )
    bridges.sort(key=lambda item: item.current_score, reverse=True)
    return bridges[:limit]


def build_roadmap_phases(skill_gaps: List[SkillGapItem]) -> List[RoadmapPhase]:
    """Group ROI-ranked gaps into actionable sprint phases."""
    active = [g for g in skill_gaps if g.gap > 0]
    if not active:
        return []

    sprint_1 = [g for g in active if g.priority_tier == "High ROI"]
    sprint_2 = [g for g in active if g.priority_tier == "Core Blocker"]
    sprint_3 = [g for g in active if g.priority_tier == "Polish"]

    # Ensure clean non-empty grouping if High ROI didn't capture anything
    if not sprint_1 and active:
        sprint_1 = active[:2]
        remaining = active[2:]
        sprint_2 = [g for g in remaining if g.weight >= 0.75]
        sprint_3 = [g for g in remaining if g.weight < 0.75]

    phase_specs = [
        (1, "Phase 1 · Highest-ROI Quick Wins", "Maximum readiness lift per study hour — tackle these first.", sprint_1),
        (2, "Phase 2 · Core Role Blockers", "High-weight foundational competencies required for role interviews.", sprint_2),
        (3, "Phase 3 · Production Polish & Depth", "Final mile depth to reach full target benchmark across the matrix.", sprint_3),
    ]

    phases: List[RoadmapPhase] = []
    for num, title, subtitle, items in phase_specs:
        if not items:
            continue
        phases.append(
            RoadmapPhase(
                phase_number=num,
                title=title,
                subtitle=subtitle,
                total_hours=round(sum(i.est_hours for i in items), 1),
                expected_readiness_gain=round(sum(i.expected_readiness_lift for i in items), 1),
                skills=items,
            )
        )
    return phases


def compare_roles_for_skills(skills: List[SkillScoreEntry]) -> List[RoleReadinessSummary]:
    """Evaluate readiness and cross-domain transferability across every target role."""
    summaries: List[RoleReadinessSummary] = []
    for role_id in ROLE_MATRIX:
        role, readiness, at_target, total_hours, gaps = compute_role_readiness_and_gaps(skills, role_id)
        strengths = [
            g.skill_name
            for g in sorted(gaps, key=lambda x: x.current_score * x.weight, reverse=True)
            if g.current_score >= 55.0
        ]
        bridges = compute_transferable_strengths(skills, role_id)
        for bridge in bridges:
            if bridge.skill_name not in strengths:
                strengths.append(bridge.skill_name)
        strengths = strengths[:4]
        top_gaps = [g.skill_name for g in gaps if g.gap > 0][:3]
        first_gap = next((g for g in gaps if g.gap > 0), None)

        summaries.append(
            RoleReadinessSummary(
                role_id=role.role_id,
                title=role.title,
                short_title=role.short_title,
                domain_track=role.domain_track,
                tagline=role.tagline,
                readiness_percent=readiness,
                readiness_tier=classify_readiness_tier(readiness),
                skills_at_target=at_target,
                total_required_skills=len(role.requirements),
                total_est_hours=total_hours,
                top_strengths=strengths,
                transferable_strengths=bridges,
                top_gaps=top_gaps,
                highest_roi_skill=first_gap.skill_name if first_gap else None,
                highest_roi_lift=first_gap.expected_readiness_lift if first_gap else 0.0,
            )
        )

    summaries.sort(key=lambda s: s.readiness_percent, reverse=True)
    return summaries


def build_full_analysis(
    skills: List[SkillScoreEntry],
    target_role: RoleId,
    profile_label: str,
    persona_id: str | None = None,
    engine_mode: str = "tfidf_hybrid",
    extraction_notes: str = "",
) -> ProfileAnalysisResponse:
    """Assemble the complete analysis payload for a profile and target role."""
    role, readiness, at_target, total_hours, gaps = compute_role_readiness_and_gaps(skills, target_role)
    phases = build_roadmap_phases(gaps)
    pivots = compare_roles_for_skills(skills)

    return ProfileAnalysisResponse(
        persona_id=persona_id,
        profile_label=profile_label,
        target_role=role,
        readiness_percent=readiness,
        readiness_tier=classify_readiness_tier(readiness),
        skills_at_target=at_target,
        total_required_skills=len(role.requirements),
        total_est_hours=total_hours,
        extracted_skills=sorted(skills, key=lambda s: s.score, reverse=True),
        skill_gaps=gaps,
        roadmap_phases=phases,
        pivot_comparisons=pivots,
        transferable_strengths=compute_transferable_strengths(skills, target_role),
        engine_mode=engine_mode,
        extraction_notes=extraction_notes
        or f"Benchmarked {len(skills)} profile skills against {role.title}.",
    )
