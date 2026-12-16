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

## Production Deployment (Render + Vercel)

The repository is prepared for a split deployment where **Vercel serves the React/Vite frontend** and **Render hosts the FastAPI backend + Postgres database**. Users only visit the single public Vercel URL; all API calls go directly from the browser to the Render backend using `VITE_API_URL`.

### 1. Backend on Render

Use the root `render.yaml` Blueprint (or configure the service manually):

- Runtime: Python
- Root Directory: `backend`
- Build Command: `pip install --upgrade pip && pip install -r requirements-render.txt`
- Start Command: `uvicorn app.main:app --host 0.0.0.0 --port $PORT --proxy-headers --forwarded-allow-ips='*'`
- Health Check Path: `/api/health`
- Database: Render Postgres, injected into `SKILLBRIDGE_DB_URL` by the Blueprint

Required Render environment variables:

| Variable | Value |
| --- | --- |
| `PYTHON_VERSION` | `3.12.8` |
| `ENVIRONMENT` | `production` |
| `FRONTEND_ORIGIN` | Your public Vercel URL, e.g. `https://your-app.vercel.app` (comma-separated if multiple) |
| `SKILLBRIDGE_DB_URL` | Auto-injected from `skillbridge-ai-adaptive-db` by `render.yaml` |
| `SKILLBRIDGE_MIGRATE_JSON` | `false` |
| `ENABLE_SENTENCE_TRANSFORMERS` | `false` |
| `GEMINI_API_KEY` | Optional, set in Render Dashboard only |
| `OPENAI_API_KEY` | Optional, set in Render Dashboard only |

- Render API health: `https://<your-render-service>.onrender.com/api/health`
- Render Swagger docs: `https://<your-render-service>.onrender.com/docs`

### 2. Frontend on Vercel

Import the same GitHub repository into Vercel. The root `vercel.json` handles the monorepo paths:

- Framework Preset: Vite
- Root Directory: repository root (leave default; `vercel.json` builds `frontend/`)
- Install Command: `cd frontend && npm ci`
- Build Command: `cd frontend && npm run build`
- Output Directory: `frontend/dist`

Add this Vercel environment variable for **Production** (and Preview if desired), then redeploy:

| Variable | Value |
| --- | --- |
| `VITE_API_URL` | `https://<your-render-service>.onrender.com/api` |

Because Vite embeds `VITE_API_URL` at build time, changing it requires a new Vercel deployment. `vercel.json` rewrites all frontend routes to `/index.html`, so refreshing any page does not produce a 404.

### 3. Wire CORS between Render and Vercel

1. Deploy Render and copy its public URL.
2. Deploy Vercel with `VITE_API_URL` set to the Render URL.
3. Copy the production Vercel domain.
4. In Render, set `FRONTEND_ORIGIN` to that Vercel URL (e.g. `https://your-app.vercel.app`) and redeploy.

The backend also trusts the current stable production alias `https://skill-bridge-ai-adaptive-skill-gap.vercel.app` as a built-in fallback, so CORS still works if `FRONTEND_ORIGIN` is unset. Add your own production domain(s) via `FRONTEND_ORIGIN` if you attach a custom domain. Localhost origins are never allowed when `ENVIRONMENT=production`.

### 4. Push the repository to GitHub

Run these from the repository root after reviewing `git status`:

```bash
git add .
git commit -m "Prepare Render and Vercel production deployment"
git push origin main
```

Never add `.env` files or real API keys. Only `.env.example` templates belong in Git.

### 5. Post-deployment verification

Replace the placeholder hostnames with the live URLs and verify:

```bash
curl https://<render-service>.onrender.com/api/health
curl -I https://<vercel-app>.vercel.app/
curl -I https://<vercel-app>.vercel.app/some/deep/route
```

Open the Vercel URL, check the browser Network tab, and confirm API requests go to `https://<render-service>.onrender.com/api/...` (not localhost and not the Vercel domain) with no CORS errors. Also confirm `https://<render-service>.onrender.com/docs` opens Swagger UI.

Render's free web service spins down after 15 minutes without traffic, so the first request after inactivity may take about a minute to wake. Free Render Postgres is capped at 1 GB and expires 30 days after creation; upgrade to a paid database before then for durable production data.

