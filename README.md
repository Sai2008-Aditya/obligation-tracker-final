# Obligation Tracker

AI-powered Legal Obligation Tracker. It converts raw contract text into
structured, risk-scored, trackable obligations through a modular
six-stage backend pipeline, exposed via a FastAPI API and a Next.js
dashboard.

```
Contract text --> [Segmentation -> Detection -> Extraction -> Dates -> Risk -> Dashboard] --> API --> Dashboard UI
```

See `ARCHITECTURE.md` for the full system design, `PIPELINE.md` for the
stage-by-stage contract, `DATA_MODEL.md` for request/response shapes, and
`AGENTS_AND_SKILLS.md` for the custom agent and skill.

## Project layout

```
.
|-- app/                     # Next.js App Router pages
|-- components/              # Dashboard UI components
|-- lib/                     # Frontend data, API client, utilities
|-- backend/
|   |-- api/                 # FastAPI app, routes, request/response models
|   |-- agent/               # Custom agent + skills
|   |   `-- skills/          # RiskExplanationSkill (custom skill)
|   |-- engine/               # Six-stage pipeline + typed models
|   |   `-- stages/
|   |-- services/            # EngineService (DI coordination layer)
|   `-- config.py            # Settings loaded from .env
|-- tests/                   # pytest suite for the backend
`-- .github/workflows/       # CI (runs the test suite on every push/PR)
```

## Running the backend

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env             # fill in ANTHROPIC_API_KEY only if you use it
python -m uvicorn backend.api.app:app --reload
```

- API root: http://127.0.0.1:8000/
- Interactive docs: http://127.0.0.1:8000/docs
- Health check: http://127.0.0.1:8000/health

Run the tests:

```bash
python -m pytest -v
```

## Running the frontend

```bash
pnpm install
pnpm dev
```

Open http://localhost:3000. The dashboard shows illustrative demo data by
default. Click **Upload contract** (top bar, sidebar "Contracts", or the
AI summary bot) to paste real contract text and see it flow through the
live backend pipeline. The frontend expects the backend at
`http://127.0.0.1:8000` by default; override with `NEXT_PUBLIC_API_URL`
in `.env.local` if you run the API elsewhere.

Both servers (`uvicorn` on :8000 and `next dev` on :3000) need to be
running for the live analysis flow to work; the rest of the dashboard
renders from local demo data with no backend required.

## Pipeline status

All six stages are implemented and covered by tests:

1. Clause Segmentation - `backend/engine/stages/segmentation.py`
2. Obligation Detection - `backend/engine/stages/detection.py`
3. Information Extraction - `backend/engine/stages/extraction.py`
4. Date Resolution - `backend/engine/stages/dates.py`
5. Risk Scoring - `backend/engine/stages/risk.py`
6. Dashboard Assembly - `backend/engine/stages/dashboard.py`

Every stage consumes and produces plain, typed Pydantic models
(`backend/engine/models.py`). This is deliberate: any stage's rule-based
implementation can later be swapped for an LLM- or ML-backed one without
any other stage needing to change, since the contract between stages is
the data model, not the implementation.

## Security note

`.env` in this repository intentionally ships with `ANTHROPIC_API_KEY`
blank. The pipeline and the shipped custom skill are fully rule-based and
do not require it. If you previously had a real key in this file, rotate
it in the Anthropic Console before using it again -- never commit real
API keys to version control.
