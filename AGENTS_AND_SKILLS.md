# Obligation Tracker - Agents & Skills

## Repository Purpose

AI-powered Legal Obligation Tracker that converts contract text into structured obligations.

## Core Pipeline

1. Clause Segmentation
2. Obligation Detection
3. Information Extraction
4. Date Resolution
5. Risk Scoring
6. Dashboard Assembly

## Custom Agent

**ObligationAgent** (`backend/agent/agent.py`)

- Wraps `EngineService` (which wraps `ObligationPipeline`) and the
  `RiskExplanationSkill` skill described below.
- `analyze(text)` runs the six-stage pipeline and returns the typed
  `PipelineResult`.
- `analyze_with_explanation(text)` runs the pipeline and layers the
  skill's plain-language insights on top, returning a plain dict with
  `summary`, `obligations`, and `insights`.
- Exposed over the API at `POST /agent/analyze`.
- The agent owns no business logic of its own; it only coordinates the
  engine service and the skill, so pipeline stages stay independent and
  testable (see AGENTS.md, "Pipeline boundaries").

## Custom Skill

**RiskExplanationSkill** (`backend/agent/skills/risk_explanation_skill.py`)

- Reads the pipeline's typed `PipelineResult` output (never re-derives
  clauses, dates, or risk scores itself).
- `explain_obligation(obligation)` returns a one-sentence, human-readable
  explanation of a single obligation (actor, action, due date, and a
  plain-language risk phrase).
- `summarize(result)` returns a portfolio-level headline plus a
  per-obligation explanation list.
- Fully deterministic and rule-based - no external API calls, no API key
  required. Works identically in local dev, CI, and production.
- Committed at `backend/agent/skills/risk_explanation_skill.py` and
  covered by `tests/test_risk_explanation_skill.py`.

## Backend

- FastAPI API: backend/api/
- Engine: backend/engine/
- Pipeline: backend/engine/pipeline.py
- Models: backend/engine/models.py
- Services (dependency-injected coordination layer): backend/services/
- Agent: backend/agent/
- Skills: backend/agent/skills/

## Testing

Run:

python -m pytest

The suite lives under `tests/` and covers every pipeline stage, the
pipeline end to end, the engine service, the custom agent, the custom
skill, and the API routes (including CORS). CI runs this same suite on
every push and pull request against `main`/`develop` (see
`.github/workflows/test.yml`).

## Engineering Rules

- Preserve the six-stage pipeline.
- Keep stages independent.
- Keep business logic inside the engine.
- Keep API routes thin.
- Do not duplicate engine logic in frontend code.
- Add tests when changing business logic.
- Never commit .env, API keys, __pycache__, or .pyc files.

## API

Start the development server with:

python -m uvicorn backend.api.app:app --reload

API documentation:

http://127.0.0.1:8000/docs

## Frontend

Start the frontend dev server with:

pnpm install
pnpm dev

The frontend calls the backend via `lib/api.ts`, which reads
`NEXT_PUBLIC_API_URL` (defaults to `http://127.0.0.1:8000`). Both servers
must be running for the "Upload contract" flow to work end to end.
