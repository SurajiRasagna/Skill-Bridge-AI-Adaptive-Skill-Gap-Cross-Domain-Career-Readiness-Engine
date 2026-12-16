"""Adaptive Diagnostic Generation, Rubric Evaluation, and Elo/Bayesian Mastery Updates."""

from __future__ import annotations

import json
import math
import os
import re
from typing import Dict, List, Optional, Tuple

import httpx
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from app.config import get_gemini_api_key
from app.data.diagnostics_bank import DIAGNOSTIC_BANK
from app.data.taxonomy import SKILL_TAXONOMY
from app.models import (
    DiagnosticEvaluateRequest,
    DiagnosticEvaluateResponse,
    DiagnosticQuestion,
    RubricMetric,
    SkillScoreEntry,
)
from app.services.roadmap_engine import build_full_analysis, compute_role_readiness_and_gaps


def _target_difficulty(current_score: float) -> str:
    if current_score < 42.0:
        return "foundational"
    if current_score < 72.0:
        return "intermediate"
    return "advanced"


def select_diagnostic_question(
    skill_id: str,
    current_score: float,
    exclude_question_ids: Optional[List[str]] = None,
) -> DiagnosticQuestion:
    """Pick a calibrated diagnostic question matching current mastery, avoiding repeats."""
    if skill_id not in DIAGNOSTIC_BANK:
        valid_ids = ", ".join(sorted(DIAGNOSTIC_BANK))
        raise KeyError(f"Unknown skill_id '{skill_id}'. Valid skill ids: {valid_ids}")

    candidates = DIAGNOSTIC_BANK[skill_id]
    excluded = set(exclude_question_ids or [])
    desired_diff = _target_difficulty(current_score)

    pool = [q for q in candidates if q["difficulty"] == desired_diff and q["question_id"] not in excluded]
    if not pool:
        pool = [q for q in candidates if q["question_id"] not in excluded]
    if not pool:
        pool = [q for q in candidates if q["difficulty"] == desired_diff] or candidates

    chosen = pool[0]
    skill_name = str(SKILL_TAXONOMY[skill_id]["name"])
    concepts = [str(c["label"]) for c in chosen["expected_concepts"]]  # type: ignore[index]

    return DiagnosticQuestion(
        question_id=str(chosen["question_id"]),
        skill_id=skill_id,
        skill_name=skill_name,
        difficulty=chosen["difficulty"],  # type: ignore[arg-type]
        difficulty_rating=float(chosen["difficulty_rating"]),
        prompt=str(chosen["prompt"]),
        focus_concepts=concepts,
        rubric_hints=[str(h) for h in chosen["rubric_hints"]],  # type: ignore[attr-defined]
        generated_by="adaptive_bank",
    )


def _find_question(skill_id: str, question_id: str) -> Dict[str, object]:
    if skill_id not in DIAGNOSTIC_BANK:
        raise KeyError(f"Unknown skill_id '{skill_id}'. Valid skill ids: {', '.join(sorted(DIAGNOSTIC_BANK))}")
    for q in DIAGNOSTIC_BANK.get(skill_id, []):
        if q["question_id"] == question_id:
            return q
    valid_ids = ", ".join(str(q["question_id"]) for q in DIAGNOSTIC_BANK.get(skill_id, []))
    raise KeyError(
        f"Question '{question_id}' not found for skill '{skill_id}'. Valid question ids: {valid_ids}"
    )


def _optional_llm_grade(
    question_prompt: str,
    model_outline: str,
    answer_text: str,
) -> Optional[Tuple[float, str]]:
    """Optionally score answer via Gemini/OpenAI if configured, returning None on failure."""
    gemini_key = (get_gemini_api_key() or "").strip()
    openai_key = os.getenv("OPENAI_API_KEY", "").strip()
    if openai_key.lower() in {"changeme", "none"}:
        openai_key = ""
    if not gemini_key and not openai_key:
        return None

    prompt = (
        "Grade the candidate's technical answer strictly from 0.0 to 1.0 against the reference outline. "
        "Return JSON with keys: score (number 0.0-1.0) and feedback (2 concise sentences).\n\n"
        f"Question: {question_prompt}\nReference: {model_outline}\nCandidate Answer: {answer_text[:2500]}"
    )

    try:
        with httpx.Client(timeout=6.0) as client:
            if gemini_key:
                gemini_model = os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite").strip() or "gemini-3.5-flash-lite"
                url = f"https://generativelanguage.googleapis.com/v1beta/models/{gemini_model}:generateContent?key={gemini_key}"
                resp = client.post(
                    url,
                    json={
                        "contents": [{"parts": [{"text": prompt}]}],
                        "generationConfig": {"responseMimeType": "application/json", "temperature": 0.1},
                    },
                )
                resp.raise_for_status()
                parsed = json.loads(resp.json()["candidates"][0]["content"]["parts"][0]["text"])
                return _parse_llm_grade(parsed)
            if openai_key:
                resp = client.post(
                    "https://api.openai.com/v1/chat/completions",
                    headers={"Authorization": f"Bearer {openai_key}"},
                    json={
                        "model": "gpt-4o-mini",
                        "response_format": {"type": "json_object"},
                        "temperature": 0.1,
                        "messages": [{"role": "user", "content": prompt}],
                    },
                )
                resp.raise_for_status()
                parsed = json.loads(resp.json()["choices"][0]["message"]["content"])
                return _parse_llm_grade(parsed)
    except Exception:
        return None
    return None


def _parse_llm_grade(parsed: object) -> Optional[Tuple[float, str]]:
    """Validate an LLM grading payload; reject non-finite scores instead of rewarding them."""
    if not isinstance(parsed, dict):
        return None
    try:
        raw_score = float(parsed["score"])
    except (KeyError, TypeError, ValueError):
        return None
    if not math.isfinite(raw_score):
        return None
    score = max(0.0, min(1.0, raw_score))
    feedback = str(parsed.get("feedback") or "").strip()
    return score, feedback or "LLM rubric grading completed."


def _term_matches(term: str, lowered_text: str) -> bool:
    """Token-boundary term match so short terms like 'ci' do not match inside unrelated words."""
    cleaned = term.lower().strip()
    if not cleaned:
        return False
    escaped = re.escape(cleaned)
    if re.fullmatch(r"[a-z0-9]+", cleaned):
        pattern = rf"(?<![a-z0-9_]){escaped}(?:s|es|ed|d|ing)?(?![a-z0-9_])"
    else:
        pattern = rf"(?<![a-z0-9_]){escaped}(?![a-z0-9_])"
    return re.search(pattern, lowered_text) is not None


def _score_answer_deterministically(
    question: Dict[str, object],
    answer_text: str,
) -> Tuple[float, List[RubricMetric], List[str], List[str], str]:
    """Evaluate answer on [0.0, 1.0] using weighted concept matching + TF-IDF similarity + depth signals."""
    cleaned = answer_text.strip()
    words = re.findall(r"[a-zA-Z0-9_+#.-]+", cleaned.lower())

    expected_concepts: List[Dict[str, object]] = question["expected_concepts"]  # type: ignore[assignment]
    if len(words) < 5:
        missed = [str(c["label"]) for c in expected_concepts]
        return (
            0.08,
            [
                RubricMetric(name="Concept Coverage", score=0.05, detail="Response is too brief to demonstrate core concepts."),
                RubricMetric(name="Semantic Alignment", score=0.10, detail="Insufficient technical detail provided."),
                RubricMetric(name="Practical Depth", score=0.08, detail="Include concrete mechanisms, tradeoffs, or code patterns."),
            ],
            [],
            missed,
            "Your response is too short to evaluate technical depth. Aim for 2–4 sentences covering the key mechanisms and tradeoffs.",
        )

    lowered = cleaned.lower()
    matched: List[str] = []
    missed: List[str] = []
    concept_score = 0.0

    for concept in expected_concepts:
        label = str(concept["label"])
        terms: List[str] = concept["terms"]  # type: ignore[assignment]
        weight = float(concept["weight"])
        hits = sum(1 for t in terms if _term_matches(str(t), lowered))
        if hits >= 2:
            concept_score += weight
            matched.append(label)
        elif hits == 1:
            concept_score += weight * 0.6
            matched.append(label)
        else:
            missed.append(label)

    concept_score = min(1.0, concept_score)

    # TF-IDF similarity against reference outline
    outline = str(question["model_answer_outline"])
    vectorizer = TfidfVectorizer(ngram_range=(1, 2), stop_words="english")
    vecs = vectorizer.fit_transform([cleaned, outline])
    raw_sim = float(cosine_similarity(vecs[0:1], vecs[1:2])[0, 0])
    semantic_score = min(1.0, raw_sim * 2.15)

    # Practical depth: length + tradeoff/reasoning markers + concrete syntax/metrics
    reasoning_markers = len(
        re.findall(
            r"\b(because|therefore|instead|prevent|avoid|tradeoff|latency|memory|scale|concurrent|verify|metric|fallback)\b",
            lowered,
        )
    )
    length_factor = min(1.0, len(words) / 48.0)
    depth_score = min(1.0, 0.45 * length_factor + 0.55 * min(1.0, reasoning_markers / 3.0))

    final_score = round(
        max(0.05, min(1.0, 0.52 * concept_score + 0.28 * semantic_score + 0.20 * depth_score)),
        2,
    )

    rubric = [
        RubricMetric(
            name="Concept Coverage",
            score=round(concept_score, 2),
            detail=f"Covered {len(matched)}/{len(expected_concepts)} core rubric concepts.",
        ),
        RubricMetric(
            name="Semantic Alignment",
            score=round(semantic_score, 2),
            detail="Alignment with reference architecture and domain terminology.",
        ),
        RubricMetric(
            name="Practical Depth",
            score=round(depth_score, 2),
            detail="Clarity of causal reasoning, concrete patterns, and edge-case tradeoffs.",
        ),
    ]

    if final_score >= 0.80:
        feedback = (
            f"Strong engineering answer covering {', '.join(matched)}. "
            + (f"To push even further, explicitly address {missed[0]}." if missed else "Clear tradeoffs and production-ready detail.")
        )
    elif final_score >= 0.52:
        feedback = (
            f"Solid foundation—you hit {', '.join(matched) if matched else 'relevant direction'}. "
            + (f"Strengthen your answer by addressing {', '.join(missed)}." if missed else "Add slightly deeper operational tradeoffs.")
        )
    else:
        feedback = (
            f"Partial answer. You missed key areas ({', '.join(missed)}). "
            f"Review the rubric hints and focus on concrete failure modes and mechanisms."
        )

    return final_score, rubric, matched, missed, feedback


def _update_mastery_elo_bayesian(
    previous_score: float,
    prior_confidence: float,
    difficulty_rating: float,
    answer_score: float,
) -> Tuple[float, float]:
    """
    Update mastery (0-100) using an Elo expected-outcome curve paired with Bayesian uncertainty gain.
    Returns (new_score, new_confidence).
    """
    expected = 1.0 / (1.0 + 10.0 ** ((difficulty_rating - previous_score) / 25.0))
    # Higher K-factor when prior confidence is lower (faster adaptation early on)
    k_factor = 24.0 * (1.20 - 0.35 * prior_confidence)
    delta = k_factor * (answer_score - expected)

    # Ensure solid passing answers (>= 0.65) on weak/mid skills provide clear positive reinforcement
    if answer_score >= 0.65 and delta < 4.0:
        delta = 4.0 + 6.5 * (answer_score - 0.65)
    elif answer_score < 0.35 and delta > -2.0:
        delta = -2.5

    new_score = round(max(8.0, min(98.0, previous_score + delta)), 1)
    new_confidence = round(min(0.98, max(0.35, prior_confidence + 0.12)), 2)
    return new_score, new_confidence


def evaluate_diagnostic_submission(request: DiagnosticEvaluateRequest) -> DiagnosticEvaluateResponse:
    """Grade diagnostic answer, update mastery, recalculate readiness, and return deltas."""
    question = _find_question(request.skill_id, request.question_id)
    skill_meta = SKILL_TAXONOMY[request.skill_id]
    skill_name = str(skill_meta["name"])

    _, prev_readiness, _, _, _ = compute_role_readiness_and_gaps(request.current_skills, request.target_role)

    score, rubric, matched, missed, feedback = _score_answer_deterministically(question, request.answer_text)
    graded_by = "deterministic_rubric_tfidf"

    llm_grade = _optional_llm_grade(
        str(question["prompt"]),
        str(question["model_answer_outline"]),
        request.answer_text,
    )
    if llm_grade is not None:
        llm_score, llm_feedback = llm_grade
        score = round(max(0.0, min(1.0, 0.55 * score + 0.45 * llm_score)), 2)
        feedback = llm_feedback
        graded_by = "hybrid_rubric_llm"

    updated_skills: List[SkillScoreEntry] = []
    previous_score = 0.0
    prior_confidence = 0.45
    found = False

    for entry in request.current_skills:
        if entry.skill_id == request.skill_id:
            found = True
            previous_score = float(entry.score)
            prior_confidence = float(entry.confidence)
            new_score, new_conf = _update_mastery_elo_bayesian(
                previous_score,
                prior_confidence,
                float(question["difficulty_rating"]),
                score,
            )
            snippets = list(entry.evidence_snippets)
            snippets.insert(0, f"Diagnostic ({question['difficulty']}, {int(round(score * 100))}%): {request.answer_text.strip()[:140]}")
            updated_skills.append(
                SkillScoreEntry(
                    skill_id=entry.skill_id,
                    skill_name=entry.skill_name,
                    category=entry.category,
                    score=new_score,
                    confidence=new_conf,
                    evidence_snippets=snippets[:3],
                    source="diagnostic",
                )
            )
        else:
            updated_skills.append(entry)

    if not found:
        new_score, new_conf = _update_mastery_elo_bayesian(
            0.0,
            prior_confidence,
            float(question["difficulty_rating"]),
            score,
        )
        updated_skills.append(
            SkillScoreEntry(
                skill_id=request.skill_id,
                skill_name=skill_name,
                category=str(skill_meta["category"]),
                score=new_score,
                confidence=new_conf,
                evidence_snippets=[f"Diagnostic ({question['difficulty']}, {int(round(score * 100))}%): {request.answer_text.strip()[:140]}"],
                source="diagnostic",
            )
        )
    else:
        new_score = next(s.score for s in updated_skills if s.skill_id == request.skill_id)

    updated_analysis = build_full_analysis(
        skills=updated_skills,
        target_role=request.target_role,
        profile_label=request.profile_label,
        persona_id=request.persona_id,
        extraction_notes=f"Updated {skill_name} mastery from {previous_score} to {new_score} after adaptive diagnostic.",
    )

    skill_delta = round(new_score - previous_score, 1)
    readiness_delta = round(updated_analysis.readiness_percent - prev_readiness, 1)

    return DiagnosticEvaluateResponse(
        question_id=request.question_id,
        skill_id=request.skill_id,
        skill_name=skill_name,
        answer_score=score,
        rubric_breakdown=rubric,
        feedback=feedback,
        matched_concepts=matched,
        missed_concepts=missed,
        previous_score=previous_score,
        new_score=new_score,
        skill_delta=skill_delta,
        previous_readiness=prev_readiness,
        new_readiness=updated_analysis.readiness_percent,
        readiness_delta=readiness_delta,
        graded_by=graded_by,
        updated_analysis=updated_analysis,
    )
