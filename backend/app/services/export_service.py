"""Markdown and JSON Career Action Plan Export Service."""

from __future__ import annotations

from datetime import datetime, timezone
import re

from app.models import ExportPlanRequest, ExportPlanResponse
from app.services.roadmap_engine import build_full_analysis


def generate_career_plan_export(request: ExportPlanRequest) -> ExportPlanResponse:
    """Build a downloadable Markdown report and structured JSON export for the user's career plan."""
    analysis = build_full_analysis(
        skills=request.skills,
        target_role=request.target_role,
        profile_label=request.profile_label,
    )

    timestamp = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    slug = re.sub(r"[^a-z0-9]+", "-", request.profile_label.lower()).strip("-") or "candidate"
    filename_base = f"skillbridge-{slug}-{request.target_role}"

    lines = [
        f"# SkillBridge AI — Career Readiness & ROI Action Plan",
        f"",
        f"- **Candidate Profile:** {request.profile_label}",
        f"- **Target Role:** {analysis.target_role.title}",
        f"- **Role Readiness:** {analysis.readiness_percent}% ({analysis.readiness_tier})",
        f"- **Skills at Target:** {analysis.skills_at_target} / {analysis.total_required_skills}",
        f"- **Total Estimated Gap Hours:** {analysis.total_est_hours} hrs",
        f"- **Generated:** {timestamp}",
        f"",
        f"## 1. ROI-Ranked Skill Gaps",
        f"",
        f"| Priority | Skill | Current | Target | Gap | Est. Hours | Readiness Lift | ROI Score |",
        f"|---|---|---:|---:|---:|---:|---:|---:|",
    ]

    for g in analysis.skill_gaps:
        lines.append(
            f"| {g.priority_tier} | {g.skill_name} | {g.current_score} | {g.target_score} | "
            f"{g.gap} | {g.est_hours}h | +{g.expected_readiness_lift}% | {g.roi_priority} |"
        )

    lines.extend(["", "## 2. Sequenced Learning Roadmap", ""])
    for phase in analysis.roadmap_phases:
        lines.append(f"### {phase.title} ({phase.total_hours} hrs · +{phase.expected_readiness_gain}% Readiness)")
        lines.append(f"_{phase.subtitle}_")
        lines.append("")
        for item in phase.skills:
            lines.append(f"- **{item.skill_name}** (Gap: {item.gap} pts, {item.est_hours} hrs, ROI {item.roi_priority})")
            lines.append(f"  - Milestone Project: {item.milestone_project}")
            for res in item.resources:
                lines.append(f"  - Resource ({res['type']}): [{res['title']}]({res['url']})")
        lines.append("")

    if analysis.transferable_strengths:
        lines.extend(["", "## 3. Transferable Cross-Domain Strengths", ""])
        for bridge in analysis.transferable_strengths:
            lines.append(
                f"- **{bridge.skill_name} ({bridge.current_score}%)** — {bridge.bridge_label}: {bridge.rationale}"
            )

    lines.extend([
        "",
        "## 4. Career Pivot Comparison Across Roles",
        "",
        "| Role | Domain Track | Readiness % | Tier | Skills Met | Est. Hours | Top ROI Focus |",
        "|---|---|---:|---|---:|---:|---|",
    ])
    for pivot in analysis.pivot_comparisons:
        lines.append(
            f"| {pivot.title} | {pivot.domain_track} | {pivot.readiness_percent}% | {pivot.readiness_tier} | "
            f"{pivot.skills_at_target}/{pivot.total_required_skills} | {pivot.total_est_hours}h | "
            f"{pivot.highest_roi_skill or 'All Targets Met'} |"
        )

    if request.diagnostic_history:
        lines.extend(["", "## 5. Adaptive Diagnostic Progress", ""])
        for item in request.diagnostic_history:
            lines.append(
                f"- **{item.get('skill_name', item.get('skill_id', 'Skill'))}**: "
                f"{item.get('previous_score')} -> {item.get('new_score')} "
                f"(Readiness {item.get('previous_readiness')}% -> {item.get('new_readiness')}%)"
            )

    markdown = "\n".join(lines)
    json_payload = {
        "generated_at": timestamp,
        "profile_label": request.profile_label,
        "target_role": analysis.target_role.model_dump(),
        "readiness_percent": analysis.readiness_percent,
        "readiness_tier": analysis.readiness_tier,
        "total_est_hours": analysis.total_est_hours,
        "extracted_skills": [s.model_dump() for s in analysis.extracted_skills],
        "skill_gaps": [g.model_dump() for g in analysis.skill_gaps],
        "roadmap_phases": [p.model_dump() for p in analysis.roadmap_phases],
        "pivot_comparisons": [c.model_dump() for c in analysis.pivot_comparisons],
        "transferable_strengths": [b.model_dump() for b in analysis.transferable_strengths],
        "diagnostic_history": request.diagnostic_history,
    }

    return ExportPlanResponse(
        filename_base=filename_base,
        markdown=markdown,
        json_payload=json_payload,
    )
