"""End-to-end tests for SkillBridge AI scoring, diagnostics, pivot comparison, and API endpoints."""

from __future__ import annotations

import sys
from pathlib import Path

from fastapi.testclient import TestClient

BACKEND_DIR = Path(__file__).resolve().parents[1]
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from app.data.diagnostics_bank import DIAGNOSTIC_BANK
from app.data.taxonomy import DEMO_PERSONAS, ROLE_MATRIX, SKILL_TAXONOMY
from app.main import app


client = TestClient(app)


def test_taxonomy_and_diagnostics_completeness() -> None:
    """Every skill referenced in any role matrix must exist in taxonomy and diagnostic bank."""
    for skill_id in SKILL_TAXONOMY:
        assert skill_id in DIAGNOSTIC_BANK
        assert len(DIAGNOSTIC_BANK[skill_id]) >= 3

    for role in ROLE_MATRIX.values():
        for req in role.requirements:
            assert req.skill_id in SKILL_TAXONOMY
            assert 0.0 <= req.weight <= 1.0
            assert 1.0 <= req.target_score <= 100.0
            assert req.hours_per_10_gap > 0.0


def test_health_and_catalog_routes() -> None:
    health = client.get("/api/health")
    assert health.status_code == 200
    assert health.json()["status"] == "ok"

    personas = client.get("/api/personas")
    assert personas.status_code == 200
    assert len(personas.json()) == len(DEMO_PERSONAS)

    roles = client.get("/api/roles")
    assert roles.status_code == 200
    assert {r["role_id"] for r in roles.json()} == set(ROLE_MATRIX.keys())
    assert len({r["domain_track"] for r in roles.json()}) >= 5


def test_ingest_roi_ordering_and_diagnostic_mastery_lift() -> None:
    ingest = client.post(
        "/api/profile/ingest",
        json={"persona_id": "maya_ml_pivot", "target_role": "ai_ml_engineer"},
    )
    assert ingest.status_code == 200
    data = ingest.json()
    assert 0.0 <= data["readiness_percent"] <= 100.0
    assert len(data["extracted_skills"]) >= 4
    assert len(data["pivot_comparisons"]) == len(ROLE_MATRIX)

    positive_gaps = [g for g in data["skill_gaps"] if g["gap"] > 0]
    assert len(positive_gaps) > 0
    # Verify ROI priority descending invariant
    roi_scores = [g["roi_priority"] for g in positive_gaps]
    assert roi_scores == sorted(roi_scores, reverse=True)

    # Pick a genuine weak skill (llm_rag_systems) for adaptive diagnostic
    rag_gap = next(g for g in positive_gaps if g["skill_id"] == "llm_rag_systems")
    q_resp = client.post(
        "/api/diagnostics/question",
        json={"skill_id": rag_gap["skill_id"], "current_score": rag_gap["current_score"]},
    )
    assert q_resp.status_code == 200
    question = q_resp.json()

    # Submit a strong, on-topic engineering response matching the calibrated question
    strong_answer = (
        "Dense embeddings often miss exact SKU identifiers, so we combine BM25 lexical keyword search with "
        "dense vector retrieval in a hybrid pipeline. We split documents along semantic headings with overlap "
        "and metadata preserved, evaluate retrieval Recall@k and MRR plus generation faithfulness and groundedness "
        "against a golden dataset, and prompt the model to include inline citations or abstain to prevent hallucination."
    )
    eval_resp = client.post(
        "/api/diagnostics/evaluate",
        json={
            "skill_id": rag_gap["skill_id"],
            "question_id": question["question_id"],
            "answer_text": strong_answer,
            "current_skills": data["extracted_skills"],
            "target_role": "ai_ml_engineer",
            "profile_label": data["profile_label"],
        },
    )
    assert eval_resp.status_code == 200
    evaluated = eval_resp.json()
    assert 0.65 <= evaluated["answer_score"] <= 1.0
    assert evaluated["new_score"] > evaluated["previous_score"]
    assert evaluated["new_readiness"] > evaluated["previous_readiness"]


def test_pivot_and_export_plan() -> None:
    ingest = client.post(
        "/api/profile/ingest",
        json={"persona_id": "devon_frontend_fs", "target_role": "fullstack_dev"},
    )
    assert ingest.status_code == 200
    skills = ingest.json()["extracted_skills"]

    recalc = client.post(
        "/api/roadmap/recalculate",
        json={"skills": skills, "target_role": "ai_ml_engineer", "profile_label": "Devon Brooks"},
    )
    assert recalc.status_code == 200
    assert recalc.json()["target_role"]["role_id"] == "ai_ml_engineer"

    export = client.post(
        "/api/export/plan",
        json={"profile_label": "Devon Brooks", "target_role": "fullstack_dev", "skills": skills},
    )
    assert export.status_code == 200
    payload = export.json()
    assert "# SkillBridge AI" in payload["markdown"]
    assert payload["json_payload"]["readiness_percent"] >= 0.0


def test_cross_domain_pivots_and_transferable_bridges() -> None:
    """Civil and hardware personas must pivot into software with HTTP 200 plus transferable strengths."""
    civil = client.post(
        "/api/profile/ingest",
        json={"persona_id": "aisha_civil_bim", "target_role": "bim_construction_tech"},
    )
    assert civil.status_code == 200
    civil_data = civil.json()
    assert civil_data["target_role"]["domain_track"] == "Civil & Core Engineering → Tech"
    assert any(skill["skill_id"] == "cad_bim_modeling" for skill in civil_data["extracted_skills"])
    assert len(civil_data["pivot_comparisons"]) == len(ROLE_MATRIX)

    civil_to_python = client.post(
        "/api/roadmap/recalculate",
        json={
            "skills": civil_data["extracted_skills"],
            "target_role": "python_backend_dev",
            "profile_label": civil_data["profile_label"],
        },
    )
    assert civil_to_python.status_code == 200
    python_data = civil_to_python.json()
    assert python_data["target_role"]["role_id"] == "python_backend_dev"
    assert python_data["readiness_percent"] >= 0.0
    assert any(bridge["skill_id"] == "cad_bim_modeling" for bridge in python_data["transferable_strengths"])

    hardware = client.post(
        "/api/profile/ingest",
        json={"persona_id": "ravi_vlsi_ai", "target_role": "ai_ml_engineer"},
    )
    assert hardware.status_code == 200
    hardware_data = hardware.json()
    assert any(skill["skill_id"] == "embedded_c_firmware" for skill in hardware_data["extracted_skills"])

    hardware_to_edge = client.post(
        "/api/roadmap/recalculate",
        json={
            "skills": hardware_data["extracted_skills"],
            "target_role": "edge_software_dev",
            "profile_label": hardware_data["profile_label"],
        },
    )
    assert hardware_to_edge.status_code == 200
    edge_data = hardware_to_edge.json()
    assert edge_data["target_role"]["domain_track"] == "Hardware → Software"
    assert edge_data["total_est_hours"] >= 0.0
    assert edge_data["readiness_percent"] >= 0.0
    assert len(edge_data["transferable_strengths"]) > 0
    assert any(
        bridge["skill_id"] in {"vlsi_hardware_design", "engineering_simulation", "industrial_automation", "iot_robotics"}
        for bridge in edge_data["transferable_strengths"]
    )


def test_user_profile_mirror_roundtrip() -> None:
    """The optional backend mirror must persist one profile keyed by normalized email."""
    email = "multi.user.verify@skillbridge.demo"
    sync = client.post(
        "/api/users/sync",
        json={
            "email": email.upper(),
            "profile": {
                "name": "Multi User",
                "targetRole": "sdet_automation",
                "readiness": 61.5,
                "diagnosticHistory": [{"skill_id": "qa_test_automation", "new_score": 72.0}],
            },
        },
    )
    assert sync.status_code == 200
    assert sync.json()["email"] == email

    listing = client.get("/api/users")
    assert listing.status_code == 200
    payload = listing.json()
    stored = {record["email"]: record for record in payload["users"]}
    assert email in stored
    assert stored[email]["profile"]["targetRole"] == "sdet_automation"


def _build_text_pdf(pages: list[str]) -> bytes:
    """Build a minimal multi-page PDF with selectable text and a valid xref table."""
    objects: list[bytes] = []
    page_ids = [3 + 2 * index for index in range(len(pages))]
    font_id = 3 + 2 * len(pages)

    objects.append(b"<< /Type /Catalog /Pages 2 0 R >>")
    kids = " ".join(f"{page_id} 0 R" for page_id in page_ids)
    objects.append(f"<< /Type /Pages /Kids [{kids}] /Count {len(pages)} >>".encode())

    for page_id, text in zip(page_ids, pages):
        stream = f"BT /F1 12 Tf 72 720 Td ({text}) Tj ET".encode()
        objects.append(
            (
                f"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] "
                f"/Contents {page_id + 1} 0 R /Resources << /Font << /F1 {font_id} 0 R >> >> >>"
            ).encode()
        )
        objects.append(
            b"<< /Length " + str(len(stream)).encode() + b" >>\nstream\n" + stream + b"\nendstream"
        )
    objects.append(b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>")

    out = bytearray(b"%PDF-1.4\n")
    offsets = [0]
    for index, obj in enumerate(objects, start=1):
        offsets.append(len(out))
        out += f"{index} 0 obj\n".encode() + obj + b"\nendobj\n"
    xref_pos = len(out)
    out += f"xref\n0 {len(objects) + 1}\n".encode()
    out += b"0000000000 65535 f \n"
    for offset in offsets[1:]:
        out += f"{offset:010d} 00000 n \n".encode()
    out += (
        f"trailer\n<< /Size {len(objects) + 1} /Root 1 0 R >>\nstartxref\n{xref_pos}\n%%EOF\n"
    ).encode()
    return bytes(out)


def _build_ooxml_wps() -> bytes:
    """Build an OOXML-based WPS Office export (zip + word/document.xml)."""
    import io
    import zipfile

    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w", zipfile.ZIP_DEFLATED) as archive:
        archive.writestr(
            "word/document.xml",
            """<?xml version="1.0" encoding="UTF-8"?>
<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">
<w:body>
<w:p><w:r><w:t>Jordan Lee - Firmware Engineer</w:t></w:r></w:p>
<w:p><w:r><w:t>Built Python pytest automation for firmware validation and Docker CI pipelines.</w:t></w:r></w:p>
</w:body></w:document>""",
        )
    return buffer.getvalue()


def test_resume_screen_multi_format_and_live_text() -> None:
    """PDF, WPS, and live-text screening must all return 200 with a full dashboard."""
    pdf_bytes = _build_text_pdf(
        [
            "Priya Shah Civil Site Engineer managed site schedules and Revit BIM coordination",
            "Automated Python SQL reporting, Docker CI pipelines, and tested REST APIs with pytest",
        ]
    )
    pdf_resp = client.post(
        "/api/resume/screen",
        files={"file": ("resume.pdf", pdf_bytes, "application/pdf")},
        data={"target_role": "bim_construction_tech"},
    )
    assert pdf_resp.status_code == 200
    pdf_data = pdf_resp.json()
    assert pdf_data["extraction_mode"] == "pdf_text"
    assert pdf_data["file_metadata"]["page_count"] == 2
    assert 0 <= pdf_data["role_match_score"] <= 100
    assert 0 <= pdf_data["ats_keyword_score"] <= 100
    assert len(pdf_data["preparation_roadmap"]) == 3
    assert pdf_data["matched_strengths"]

    wps_resp = client.post(
        "/api/resume/screen",
        files={"file": ("resume.wps", _build_ooxml_wps(), "application/octet-stream")},
        data={"target_role": "edge_software_dev"},
    )
    assert wps_resp.status_code == 200
    assert wps_resp.json()["extraction_mode"] == "document_text"

    live_resp = client.post(
        "/api/resume/screen",
        data={
            "target_role": "python_backend_dev",
            "live_resume_text": (
                "Software analyst writing basic scripts for data cleanup and ad-hoc reporting. "
                "Manual testing of web features before release. Worked on REST endpoints and SQL "
                "queries for internal dashboards."
            ),
            "target_job_description": "Python, Docker, REST APIs, pytest, SQL, CI/CD",
        },
    )
    assert live_resp.status_code == 200
    live_data = live_resp.json()
    assert live_data["input_mode"] == "live_text"
    assert live_data["extraction_mode"] == "live_text"
    assert len(live_data["word_changes"]) >= 1
    assert live_data["missing_keywords"]
    assert live_data["file_metadata"]["target_job_keywords"]

    combined_resp = client.post(
        "/api/resume/screen",
        files={"file": ("resume.pdf", pdf_bytes, "application/pdf")},
        data={
            "target_role": "fullstack_dev",
            "live_resume_text": "Built React dashboards and tested REST APIs with SQL and Docker.",
        },
    )
    assert combined_resp.status_code == 200
    assert combined_resp.json()["input_mode"] == "combined"

    alias_resp = client.post(
        "/api/resume/optimize-image",
        data={"target_role": "data_analyst", "live_resume_text": "SQL dashboards and A/B testing " * 4},
    )
    assert alias_resp.status_code == 200
    assert alias_resp.json()["target_role"]["role_id"] == "data_analyst"


def test_resume_screen_rejects_oversized_upload() -> None:
    """Files above the 25 MB policy must fail with a clear 413 response."""
    oversized = b"0" * (25 * 1024 * 1024 + 1024)
    resp = client.post(
        "/api/resume/screen",
        files={"file": ("huge.pdf", oversized, "application/pdf")},
        data={"target_role": "ai_ml_engineer"},
    )
    assert resp.status_code == 413
    assert "exceeds the 25 MB upload limit" in resp.json()["detail"]


def test_resume_screen_rejects_unsupported_and_missing_input() -> None:
    unsupported = client.post(
        "/api/resume/screen",
        files={"file": ("resume.exe", b"MZ binary", "application/octet-stream")},
        data={"target_role": "ai_ml_engineer"},
    )
    assert unsupported.status_code == 415

    missing = client.post(
        "/api/resume/screen",
        data={"target_role": "ai_ml_engineer"},
    )
    assert missing.status_code == 400


def test_ingest_accepts_persona_aliases_and_canonicalizes_id() -> None:
    # Exact id, spaced/case variant, full name, and unique short alias all resolve.
    for reference, expected_id in [
        ("maya_ml_pivot", "maya_ml_pivot"),
        ("  Maya ML Pivot  ", "maya_ml_pivot"),
        ("Maya Lin", "maya_ml_pivot"),
        ("maya", "maya_ml_pivot"),
        ("devon", "devon_frontend_fs"),
        ("civil", "aisha_civil_bim"),
    ]:
        response = client.post(
            "/api/profile/ingest",
            json={"persona_id": reference, "target_role": "ai_ml_engineer"},
        )
        assert response.status_code == 200, (reference, response.text)
        assert response.json()["persona_id"] == expected_id, reference

    # Unknown persona with custom text still analyzes instead of failing.
    custom = client.post(
        "/api/profile/ingest",
        json={
            "persona_id": "person_1",
            "target_role": "data_analyst",
            "raw_text": "Operations analyst building SQL dashboards, Python reporting, and A/B test readouts.",
        },
    )
    assert custom.status_code == 200
    assert custom.json()["persona_id"] is None

    # Unknown persona without text returns a 404 that lists the valid ids.
    unknown = client.post(
        "/api/profile/ingest",
        json={"persona_id": "person_1", "target_role": "ai_ml_engineer"},
    )
    assert unknown.status_code == 404
    detail = unknown.json()["detail"]
    assert "maya_ml_pivot" in detail and "raw_text" in detail

