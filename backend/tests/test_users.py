"""Multi-user profile management, isolation, switching, and resume association tests."""

from __future__ import annotations

import sys
import uuid
from pathlib import Path

from fastapi.testclient import TestClient

BACKEND_DIR = Path(__file__).resolve().parents[1]
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from app.main import app

client = TestClient(app)


def _unique(tag: str) -> str:
    return f"{tag}.{uuid.uuid4().hex[:8]}@skillbridge.test"


def _create(full_name: str, email: str, current_role: str, target_role: str, **extra):
    payload = {
        "full_name": full_name,
        "email": email,
        "current_role": current_role,
        "target_role": target_role,
        "years_experience": 2,
        "current_skills": ["Python", "SQL"],
        "career_domain": "Data & AI",
        "transition_details": "Targeting a role switch with portfolio projects.",
        **extra,
    }
    response = client.post("/api/users", json=payload)
    assert response.status_code == 201, response.text
    return response.json()


def test_create_list_get_update_delete_profile() -> None:
    email = _unique("anugna")
    created = _create("Anugna Reddy", email, "Student", "ai_ml_engineer", phone="+91 90000 00000")
    assert created["id"]
    assert created["full_name"] == "Anugna Reddy"
    assert created["email"] == email
    assert created["initials"] == "AR"
    assert created["workspace"] == {}

    listing = client.get("/api/users")
    assert listing.status_code == 200
    users = listing.json()["users"]
    assert any(user["id"] == created["id"] for user in users)

    fetched = client.get(f"/api/users/{created['id']}")
    assert fetched.status_code == 200
    assert fetched.json()["current_role"] == "Student"

    updated = client.put(
        f"/api/users/{created['id']}",
        json={"current_role": "Junior ML Intern", "years_experience": 2.5, "target_role": "data_analyst"},
    )
    assert updated.status_code == 200
    assert updated.json()["current_role"] == "Junior ML Intern"
    assert updated.json()["years_experience"] == 2.5
    assert updated.json()["target_role"] == "data_analyst"

    deleted = client.delete(f"/api/users/{created['id']}")
    assert deleted.status_code == 200
    assert client.get(f"/api/users/{created['id']}").status_code == 404


def test_profiles_are_independent_and_switch_active() -> None:
    email_a = _unique("anugna")
    email_b = _unique("rahul")
    user_a = _create("Anugna Reddy", email_a, "Student", "ai_ml_engineer")
    user_b = _create("Rahul Verma", email_b, "Frontend Developer", "fullstack_dev")

    # Two different resumes + independent skill states.
    resume_a = client.post(
        "/api/resume/screen",
        data={
            "target_role": "ai_ml_engineer",
            "user_id": user_a["id"],
            "live_resume_text": (
                "Student building Python machine learning notebooks, NumPy data cleaning, "
                "scikit-learn models, and a RAG chatbot with embeddings."
            ),
        },
    )
    assert resume_a.status_code == 200
    resume_b = client.post(
        "/api/resume/screen",
        data={
            "target_role": "fullstack_dev",
            "user_id": user_b["id"],
            "live_resume_text": (
                "Frontend developer building React and TypeScript interfaces, REST APIs, "
                "SQL queries, Docker containers, and CI/CD pipelines."
            ),
        },
    )
    assert resume_b.status_code == 200
    assert resume_a.json()["resume_id"] != resume_b.json()["resume_id"]

    resumes_a = client.get(f"/api/users/{user_a['id']}/resumes").json()["resumes"]
    resumes_b = client.get(f"/api/users/{user_b['id']}/resumes").json()["resumes"]
    assert len(resumes_a) == 1 and resumes_a[0]["is_active"] is True
    assert len(resumes_b) == 1 and resumes_b[0]["is_active"] is True
    assert resumes_a[0]["filename"] is None
    assert resumes_b[0]["filename"] is None

    # Workspace updates must never bleed across profiles.
    workspace_a = {
        "skills": [{"skill_id": "python", "skill_name": "Python Engineering", "score": 72}],
        "readiness": 61.5,
        "diagnosticHistory": [{"skill_id": "python", "new_score": 72}],
    }
    workspace_b = {
        "skills": [{"skill_id": "react_frontend", "skill_name": "React Frontend", "score": 88}],
        "readiness": 74.0,
        "diagnosticHistory": [{"skill_id": "react_frontend", "new_score": 88}],
    }
    assert client.put(f"/api/users/{user_a['id']}/workspace", json={"workspace": workspace_a}).status_code == 200
    assert client.put(f"/api/users/{user_b['id']}/workspace", json={"workspace": workspace_b}).status_code == 200

    stored_a = client.get(f"/api/users/{user_a['id']}").json()
    stored_b = client.get(f"/api/users/{user_b['id']}").json()
    assert stored_a["workspace"]["readiness"] == 61.5
    assert stored_b["workspace"]["readiness"] == 74.0
    assert stored_a["workspace"]["skills"][0]["skill_id"] == "python"
    assert stored_b["workspace"]["skills"][0]["skill_id"] == "react_frontend"

    switch_a = client.post(f"/api/users/{user_a['id']}/switch")
    assert switch_a.status_code == 200
    assert switch_a.json()["active_user_id"] == user_a["id"]
    switch_b = client.post(f"/api/users/{user_b['id']}/switch")
    assert switch_b.status_code == 200
    assert client.get("/api/users").json()["active_user_id"] == user_b["id"]

    # Removing A's resume leaves B's resume untouched.
    removed = client.delete(f"/api/users/{user_a['id']}/resume")
    assert removed.status_code == 200
    assert removed.json()["deleted"] == 1
    assert client.get(f"/api/users/{user_a['id']}/resumes").json()["resumes"] == []
    assert len(client.get(f"/api/users/{user_b['id']}/resumes").json()["resumes"]) == 1

    client.delete(f"/api/users/{user_a['id']}")
    client.delete(f"/api/users/{user_b['id']}")


def test_profile_validation_errors() -> None:
    email = _unique("validation")
    valid = _create("Validation User", email, "Analyst", "data_analyst")

    duplicate = client.post(
        "/api/users",
        json={
            "full_name": "Another User",
            "email": email.upper(),
            "current_role": "Analyst",
            "target_role": "data_analyst",
        },
    )
    assert duplicate.status_code == 409

    invalid_email = client.post(
        "/api/users",
        json={
            "full_name": "Bad Email",
            "email": "not-an-email",
            "current_role": "Analyst",
            "target_role": "data_analyst",
        },
    )
    assert invalid_email.status_code == 422

    invalid_role = client.post(
        "/api/users",
        json={
            "full_name": "Bad Role",
            "email": _unique("bad-role"),
            "current_role": "Analyst",
            "target_role": "not_a_role",
        },
    )
    assert invalid_role.status_code == 422

    negative_years = client.post(
        "/api/users",
        json={
            "full_name": "Negative Years",
            "email": _unique("negative"),
            "current_role": "Analyst",
            "target_role": "data_analyst",
            "years_experience": -2,
        },
    )
    assert negative_years.status_code == 422

    missing_name = client.post(
        "/api/users",
        json={
            "email": _unique("missing-name"),
            "current_role": "Analyst",
            "target_role": "data_analyst",
        },
    )
    assert missing_name.status_code == 422

    unknown = client.get("/api/users/does-not-exist")
    assert unknown.status_code == 404

    client.delete(f"/api/users/{valid['id']}")


def test_legacy_sync_endpoint_still_works() -> None:
    email = _unique("legacy-sync")
    response = client.post(
        "/api/users/sync",
        json={
            "email": email,
            "profile": {
                "name": "Legacy Sync User",
                "currentRole": "Backend Developer",
                "targetRole": "python_backend_dev",
                "yearsExperience": 4,
                "currentSkills": ["Python", "SQL"],
                "workspace": {"readiness": 66.0, "skills": []},
            },
        },
    )
    assert response.status_code == 200
    record = response.json()
    assert record["email"] == email
    assert record["profile"]["targetRole"] == "python_backend_dev"
    assert record["id"]

    fetched = client.get(f"/api/users/{record['id']}")
    assert fetched.status_code == 200
    assert fetched.json()["full_name"] == "Legacy Sync User"
    assert fetched.json()["workspace"]["readiness"] == 66.0

    client.delete(f"/api/users/{record['id']}")
