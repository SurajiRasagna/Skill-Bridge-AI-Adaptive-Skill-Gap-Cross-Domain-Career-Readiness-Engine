"""Profile & Evidence Ingestion Engine with TF-IDF, optional SentenceTransformer, and optional LLM enrichment."""

from __future__ import annotations

import json
import os
import re
from typing import Dict, List, Optional, Tuple

import httpx
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from app.data.taxonomy import SKILL_TAXONOMY
from app.models import SkillScoreEntry

_STRONG_SIGNALS = re.compile(
    r"\b(architected|deployed|production|optimized|built|designed|implemented|engineered|"
    r"fine-tuned|scaled|automated|led|maintained|shipped|benchmarked|orchestrated)\b",
    re.IGNORECASE,
)
_METRIC_SIGNALS = re.compile(r"(\d+\s*%|\d+\s*[mkb]\+|\d+\+?\s*years?|\bp9[59]\b|\b\d+ms\b)", re.IGNORECASE)
_NOVICE_SIGNALS = re.compile(
    r"\b(learning|studying|exploring|basic|simple|familiar with|beginner|introductory|hackathon|experimented)\b",
    re.IGNORECASE,
)

_EMBEDDER_CACHE: Dict[str, object] = {"attempted": False, "model": None}


def _try_get_sentence_transformer():
    """Lazily load a locally cached SentenceTransformer model without triggering network downloads."""
    if _EMBEDDER_CACHE["attempted"]:
        return _EMBEDDER_CACHE["model"]
    _EMBEDDER_CACHE["attempted"] = True
    if os.getenv("ENABLE_SENTENCE_TRANSFORMERS", "false").lower() != "true":
        return None
    try:
        from sentence_transformers import SentenceTransformer

        model_name = os.getenv("SENTENCE_TRANSFORMER_MODEL", "all-MiniLM-L6-v2")
        model = SentenceTransformer(model_name, local_files_only=True)
        _EMBEDDER_CACHE["model"] = model
        return model
    except Exception:
        _EMBEDDER_CACHE["model"] = None
        return None


def _split_clauses(raw_text: str) -> List[str]:
    """Split resume or project text into clean, readable evidence clauses."""
    lines = [line.strip(" \t•-*") for line in raw_text.splitlines() if line.strip()]
    clauses: List[str] = []
    for line in lines:
        parts = re.split(r"(?<=[.;])\s+", line)
        for part in parts:
            cleaned = part.strip()
            if len(cleaned) >= 12:
                clauses.append(cleaned)
    return clauses if clauses else ([raw_text.strip()] if raw_text.strip() else [])


def _match_terms(text: str, terms: List[str]) -> List[str]:
    """Return distinct matching terms using safe token boundaries."""
    hits: List[str] = []
    lowered = text.lower()
    for term in terms:
        t = term.lower().strip()
        if not t:
            continue
        pattern = r"(?<![a-z0-9_])" + re.escape(t) + r"(?![a-z0-9_])"
        if re.search(pattern, lowered):
            hits.append(term)
    return hits


def _compute_tfidf_matrix(clauses: List[str], skill_ids: List[str]) -> np.ndarray:
    """Compute cosine similarity matrix of shape (num_clauses, num_skills)."""
    skill_docs = []
    for sid in skill_ids:
        meta = SKILL_TAXONOMY[sid]
        doc = " ".join(
            [
                str(meta["name"]),
                str(meta["concept_description"]),
                " ".join(meta["aliases"]),  # type: ignore[arg-type]
                " ".join(meta["keywords"]),  # type: ignore[arg-type]
            ]
        )
        skill_docs.append(doc)

    vectorizer = TfidfVectorizer(ngram_range=(1, 2), stop_words="english")
    matrix = vectorizer.fit_transform(clauses + skill_docs)
    clause_vecs = matrix[: len(clauses)]
    skill_vecs = matrix[len(clauses) :]
    return cosine_similarity(clause_vecs, skill_vecs)


def _compute_semantic_matrix(clauses: List[str], skill_ids: List[str], model) -> Optional[np.ndarray]:
    """Compute dense embedding cosine similarity if SentenceTransformer is available locally."""
    try:
        skill_docs = [
            f"{SKILL_TAXONOMY[sid]['name']}: {SKILL_TAXONOMY[sid]['concept_description']}"
            for sid in skill_ids
        ]
        clause_embs = model.encode(clauses, normalize_embeddings=True)
        skill_embs = model.encode(skill_docs, normalize_embeddings=True)
        return np.matmul(clause_embs, skill_embs.T)
    except Exception:
        return None


def _optional_llm_enrichment(raw_text: str, baseline_skills: List[SkillScoreEntry]) -> Optional[Dict[str, float]]:
    """Optionally refine scores via Gemini/OpenAI if configured, returning None on any failure."""
    gemini_key = os.getenv("GEMINI_API_KEY", "").strip()
    openai_key = os.getenv("OPENAI_API_KEY", "").strip()
    if not gemini_key and not openai_key:
        return None

    skill_list = ", ".join(f"{sid} ({SKILL_TAXONOMY[sid]['name']})" for sid in SKILL_TAXONOMY)
    prompt = (
        "Given the candidate text below, estimate proficiency scores (0-100) ONLY for skills clearly evidenced in the text. "
        f"Valid skill_ids: {skill_list}. Return strict JSON object mapping skill_id to numeric score.\n\nText:\n{raw_text[:4000]}"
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
                text = resp.json()["candidates"][0]["content"]["parts"][0]["text"]
                parsed = json.loads(text)
                return {k: float(v) for k, v in parsed.items() if k in SKILL_TAXONOMY}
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
                text = resp.json()["choices"][0]["message"]["content"]
                parsed = json.loads(text)
                return {k: float(v) for k, v in parsed.items() if k in SKILL_TAXONOMY}
    except Exception:
        return None
    return None


def extract_skills_from_text(
    raw_text: str, use_semantic_model: bool = True
) -> Tuple[List[SkillScoreEntry], str, str]:
    """
    Extract skills, proficiency scores (0-100), confidence, and verbatim evidence snippets
    from raw resume/project text using deterministic TF-IDF + rule-based signal scoring,
    with optional local SentenceTransformer or LLM enrichment.
    """
    clauses = _split_clauses(raw_text)
    if not clauses:
        return [], "tfidf_hybrid", "No text provided for skill extraction."

    skill_ids = list(SKILL_TAXONOMY.keys())
    tfidf_sims = _compute_tfidf_matrix(clauses, skill_ids)

    semantic_sims = None
    engine_mode = "tfidf_hybrid"
    if use_semantic_model:
        st_model = _try_get_sentence_transformer()
        if st_model is not None:
            semantic_sims = _compute_semantic_matrix(clauses, skill_ids, st_model)
            if semantic_sims is not None:
                engine_mode = "sentence_transformer_hybrid"

    extracted: List[SkillScoreEntry] = []

    for col_idx, sid in enumerate(skill_ids):
        meta = SKILL_TAXONOMY[sid]
        aliases: List[str] = meta["aliases"]  # type: ignore[assignment]
        keywords: List[str] = meta["keywords"]  # type: ignore[assignment]

        matched_clauses: List[Tuple[float, str]] = []
        all_alias_hits: set[str] = set()
        all_kw_hits: set[str] = set()
        strong_count = 0
        metric_count = 0
        novice_count = 0

        for row_idx, clause in enumerate(clauses):
            alias_hits = _match_terms(clause, aliases)
            kw_hits = _match_terms(clause, keywords)
            tfidf_score = float(tfidf_sims[row_idx, col_idx])
            sem_score = float(semantic_sims[row_idx, col_idx]) if semantic_sims is not None else 0.0

            relevance = (
                len(alias_hits) * 0.45
                + len(kw_hits) * 0.25
                + tfidf_score * 1.4
                + sem_score * 0.65
            )
            if alias_hits or len(kw_hits) >= 2 or (tfidf_score >= 0.16 and kw_hits) or sem_score >= 0.42:
                matched_clauses.append((relevance, clause))
                all_alias_hits.update(alias_hits)
                all_kw_hits.update(kw_hits)
                if _STRONG_SIGNALS.search(clause):
                    strong_count += 1
                if _METRIC_SIGNALS.search(clause):
                    metric_count += 1
                if _NOVICE_SIGNALS.search(clause):
                    novice_count += 1

        if not matched_clauses:
            continue

        matched_clauses.sort(key=lambda item: item[0], reverse=True)
        top_snippets = [clause for _, clause in matched_clauses[:3]]
        max_tfidf = float(np.max(tfidf_sims[:, col_idx]))
        max_sem = float(np.max(semantic_sims[:, col_idx])) if semantic_sims is not None else 0.0

        # Deterministic proficiency estimation calibrated to 0-100
        base = 34.0
        breadth_bonus = min(22.0, len(all_alias_hits) * 9.0 + len(all_kw_hits) * 4.5)
        depth_bonus = min(18.0, strong_count * 7.5 + metric_count * 6.0)
        evidence_bonus = min(10.0, (len(matched_clauses) - 1) * 4.5)
        similarity_bonus = min(14.0, max_tfidf * 26.0 + max_sem * 12.0)
        novice_penalty = min(24.0, novice_count * 11.0)

        raw_score = base + breadth_bonus + depth_bonus + evidence_bonus + similarity_bonus - novice_penalty
        score = round(float(max(18.0, min(95.0, raw_score))), 1)

        confidence = round(
            float(min(0.96, 0.48 + 0.12 * len(matched_clauses) + 0.08 * len(all_alias_hits) + 0.15 * max_tfidf)),
            2,
        )

        extracted.append(
            SkillScoreEntry(
                skill_id=sid,
                skill_name=str(meta["name"]),
                category=str(meta["category"]),
                score=score,
                confidence=confidence,
                evidence_snippets=top_snippets,
                source="extracted",
            )
        )

    llm_overrides = _optional_llm_enrichment(raw_text, extracted)
    if llm_overrides:
        engine_mode = f"{engine_mode}+llm"
        by_id = {entry.skill_id: entry for entry in extracted}
        for sid, llm_score in llm_overrides.items():
            bounded = round(max(10.0, min(98.0, llm_score)), 1)
            if sid in by_id:
                by_id[sid].score = round(0.65 * by_id[sid].score + 0.35 * bounded, 1)
                by_id[sid].confidence = min(0.98, round(by_id[sid].confidence + 0.08, 2))
        extracted = list(by_id.values())

    extracted.sort(key=lambda item: item.score, reverse=True)
    notes = (
        f"Parsed {len(clauses)} profile clauses and detected {len(extracted)} verified skills "
        f"using {engine_mode.replace('_', ' ')}."
    )
    return extracted, engine_mode, notes
