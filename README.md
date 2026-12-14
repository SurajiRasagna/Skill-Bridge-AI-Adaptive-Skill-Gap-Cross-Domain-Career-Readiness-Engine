# SkillBridge AI

**Real-Time Skill-Gap & Adaptive Career Readiness Engine**

SkillBridge AI is an end-to-end AI/ML career intelligence web application designed to evaluate resumes or project descriptions, benchmark proficiency against weighted role matrices, prioritize learning by ROI, run adaptive rubric-graded diagnostics with Elo/Bayesian mastery updates, and simulate career pivots across engineering tracks. It supports multiple independent user workspaces (keyed by email) with per-user skills, diagnostics, target roles, and readiness history.

## Architecture

- **`backend/`** — Python 3.10+ / FastAPI / Uvicorn / Pydantic / scikit-learn / NumPy / optional `sentence-transformers`
  - `app/data/taxonomy.py`: 27 canonical skills, 11 weighted target roles across 6 domain tracks (Hardware → Software, Civil & Core Engineering → Tech, Business & Non-Tech → Tech, Data & AI, Software Engineering, Cloud & DevOps), 7 demo personas, and cross-domain transferable-skill bridges.
  - `app/data/diagnostics_bank.py`: 81 calibrated diagnostic scenarios (Foundational / Intermediate / Advanced across all 27 skills).
  - `app/services/nlp_engine.py`: Hybrid TF-IDF + keyword/evidence-signal extractor with safe offline-first `sentence-transformers` and optional LLM enrichment.
  - `app/services/roadmap_engine.py`: Weighted Role Readiness %, `gap = max(0, target - current)`, `est_hours`, `expected_readiness_lift`, `roi_priority = (gap * weight) / max(1, est_hours)`, and transferable cross-domain strengths.
  - `app/services/diagnostic_engine.py`: Calibrated question selection, `0.0–1.0` rubric + TF-IDF scoring, Elo/Bayesian mastery updates, and before/after readiness deltas.
  - `app/services/export_service.py`: Markdown and JSON career plan export, including domain-track pivot comparisons and transferable strengths.
  - `app/services/resume_optimizer.py`: Multi-format resume ingestion and screening. Extracts text from PDFs (`pypdf` → Gemini), images (`Gemini Vision` → local OCR → offline sample), WPS Office (`OOXML`/legacy binary recovery), and plain text; then returns a Role Match % + ATS alignment score, matched strengths with verbatim evidence, ranked missing keywords/gaps, role-switch word/bullet upgrades, and a 3-phase preparation roadmap.
  - `app/config.py`: `MAX_RESUME_UPLOAD_MB = 25` plus the accepted resume extensions/MIME types. `get_gemini_api_key()` remains the single API-key accessor, and every screening path stays deterministic when no key is configured.
  - `app/main.py`: REST API plus an optional JSON profile mirror at `/api/users` and `/api/users/sync` (browser localStorage remains authoritative). `POST /api/resume/screen` (alias `POST /api/resume/optimize-image`) accepts `file` (optional `UploadFile`), `live_resume_text` (optional `Form`), `target_role` (Form), and `target_job_description` (optional `Form`).
- **`frontend/`** — React + Vite + Tailwind CSS + Recharts + Lucide React + Axios
  - `src/lib/userStore.js`: multi-user workspace store that keeps each email's extracted skills, evidence, diagnostic mastery, target role, readiness history, and latest resume screening isolated.
  - `src/components/HeaderBar.jsx`: active-user switcher with quick workspace switching and “Add Another User”.
  - `src/components/ResumeOptimizerPanel.jsx`: drag-and-drop resume studio for PDF, JPG/JPEG, PNG, WEBP, BMP, and WPS Office files up to 25 MB with image/PDF preview, upload progress, a Live Data Input tab for immediate screening without a file, and a screening dashboard (Role Match %, ATS %, matched evidence, missing keywords, apply/copy upgrades, and the 3-phase roadmap).

## Local Setup & Run

### 1. Backend
```bash
cd backend
python -m venv .venv --system-site-packages
.venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

Run backend tests:
```bash
cd backend
.venv\Scripts\python -m pytest -v
```

### 2. Frontend
```bash
cd frontend
npm install
npm run dev
```

Open `http://localhost:5173`. Vite proxies `/api` requests to `http://127.0.0.1:8000`.

## Resume Upload & Screening

The **Resume Upload & Screening** tab accepts:

- Images: `.jpg`, `.jpeg`, `.png`, `.webp`, `.bmp` (photos/screenshots exported from WPS Office)
- Documents: `.pdf`, plus WPS Office `.wps`, `.doc`, `.docx` (OOXML text, or recovered readable text from legacy binaries)
- Text: `.txt`, `.md`, `.rtf`

The maximum upload size is **25 MB**. Screening can also run on **Live Data Input** with no file, and every request may include an optional `target_job_description` for sharper ATS matching.

```bash
# Live-data screening (no file)
curl -X POST http://127.0.0.1:8000/api/resume/screen \
  -F "target_role=fullstack_dev" \
  -F "live_resume_text=<pasted resume bullets>" \
  -F "target_job_description=React TypeScript REST APIs SQL CI/CD"

# File screening (PDF / image / WPS Office)
curl -X POST http://127.0.0.1:8000/api/resume/screen \
  -F "file=@resume.pdf" \
  -F "target_role=data_analyst"
```

With `GEMINI_API_KEY` configured, Gemini Vision/document reading augments extraction. Without a key, the endpoint still returns HTTP 200 using `pypdf`, OOXML/binary text recovery, local OCR (when available), and a deterministic offline sample so the full screening dashboard always renders.

