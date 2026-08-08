# Architecture

## Executive summary

This project is a Python obligation-engine application for turning source clauses into structured, actionable obligation insights. Its core is a modular, six-stage processing pipeline. Each stage has a single responsibility and produces an explicit hand-off to the next stage:

1. Clause Segmentation
2. Obligation Detection
3. Information Extraction
4. Date Resolution
5. Risk Scoring
6. Dashboard Assembly

The pipeline stages must remain separate. This keeps the reasoning path inspectable, supports targeted testing, and allows individual stages to improve without rewriting the engine.

## Problem statement

Important obligations can be buried in long, unstructured source text. Reviewing those materials manually is time-consuming and can make dates, owners, conditions, and risk difficult to track consistently. The engine provides a structured path from clauses to dashboard-ready obligation information.

## Project goals

- Process source clauses through a clear, traceable obligation pipeline.
- Preserve modular stage boundaries so each concern can be developed and tested independently.
- Produce data suitable for a dashboard or other presentation layer.
- Make the system understandable to hackathon judges, contributors, and future maintainers.
- Leave room for future LLM-assisted interpretation without making the current architecture depend on it.

## Technology stack

| Area | Technology | Status |
|---|---|---|
| Core processing engine | Python 3.12+, Pydantic v2 | Implemented |
| Processing model | Modular six-stage pipeline | Implemented |
| API layer | FastAPI + Uvicorn (`backend/api/`) | Implemented |
| Agent / skill layer | `ObligationAgent` + `RiskExplanationSkill` (`backend/agent/`) | Implemented |
| Dependency injection | FastAPI `Depends`, constructor injection in services/agent | Implemented |
| Frontend | Next.js 16 (App Router), React 19, Tailwind CSS v4, shadcn/base-ui | Implemented |
| Testing | pytest (`tests/`) | Implemented |
| CI/CD | GitHub Actions (`.github/workflows/test.yml`) | Implemented |
| Persistence | None (stateless, in-memory per request) | Not present |

There is no database or queue in this delivery. Every `/analyze` and `/agent/analyze` request runs the pipeline fresh; no obligation state is persisted between requests. See DATA_MODEL.md for the exact request/response shapes.

## System architecture

The core system receives clause-oriented text, processes it through six discrete stages, and creates dashboard-ready output. The dashboard assembly stage is the boundary between processing and presentation. Any UI, API, storage, or external integration should consume or expose the stage output without collapsing the pipeline.

```mermaid
flowchart LR
    Source["Source text / clauses"] --> S1["1. Clause Segmentation"]
    S1 --> S2["2. Obligation Detection"]
    S2 --> S3["3. Information Extraction"]
    S3 --> S4["4. Date Resolution"]
    S4 --> S5["5. Risk Scoring"]
    S5 --> S6["6. Dashboard Assembly"]
    S6 --> Consumer["Dashboard-ready output"]

    API["API layer (when present)"] -. exposes .-> S6
    UI["Frontend (when present)"] -. consumes .-> API
```

## Component diagram

```mermaid
flowchart TB
    Input["Input document or clause text"]
    subgraph Engine["Python obligation engine"]
        Segmentation["Clause Segmentation"]
        Detection["Obligation Detection"]
        Extraction["Information Extraction"]
        Dates["Date Resolution"]
        Risk["Risk Scoring"]
        Assembly["Dashboard Assembly"]
    end
    Output["Dashboard model / presentation payload"]

    Input --> Segmentation --> Detection --> Extraction --> Dates --> Risk --> Assembly --> Output
```

## Sequence diagram

```mermaid
sequenceDiagram
    participant C as Caller
    participant P1 as Clause Segmentation
    participant P2 as Obligation Detection
    participant P3 as Information Extraction
    participant P4 as Date Resolution
    participant P5 as Risk Scoring
    participant P6 as Dashboard Assembly

    C->>P1: Provide source text or clauses
    P1->>P2: Segmented clauses
    P2->>P3: Candidate obligations
    P3->>P4: Extracted obligation attributes
    P4->>P5: Date-enriched obligations
    P5->>P6: Risk-enriched obligations
    P6-->>C: Dashboard-ready result
```

## Data flow

1. Source material enters the engine as text or clause-oriented input.
2. Clause Segmentation defines the units that the engine will evaluate.
3. Obligation Detection identifies which units represent candidate obligations.
4. Information Extraction adds structured information available in those candidates.
5. Date Resolution interprets date-related information into a consistent form where possible.
6. Risk Scoring assigns a risk assessment using the extracted and resolved information.
7. Dashboard Assembly packages the processed obligation data for display or another consuming interface.

Each transformation should retain sufficient provenance to explain which clause produced an obligation and how later stage outputs were derived.

## Six-stage pipeline

### 1. Clause Segmentation

Separates input into the individual clauses or clause-like units that downstream stages inspect. Its output defines the processing scope for the remainder of a run.

### 2. Obligation Detection

Evaluates segmented clauses for obligation signals and selects or labels candidate obligations. It should not resolve dates, compute risk, or construct presentation output.

### 3. Information Extraction

Extracts structured facts expressed by a detected obligation. The exact fields are defined by the engine's models; examples can include the underlying clause and any explicitly expressed obligation details.

### 4. Date Resolution

Processes date-related information from extracted facts. This stage is responsible for interpreting available temporal references rather than detecting obligations or assigning risk.

### 5. Risk Scoring

Calculates or assigns the obligation risk assessment based on the information available after extraction and date resolution.

### 6. Dashboard Assembly

Builds the final dashboard-oriented representation from risk-enriched obligations. It is a composition stage, not a place to repeat extraction or scoring logic.

See [PIPELINE.md](PIPELINE.md) for the detailed stage contract.

## Backend architecture

The Python obligation engine (`backend/engine/`) is the backend core. Its internal architecture is pipeline-oriented: each stage (`backend/engine/stages/*.py`) consumes the output of the preceding stage and emits a defined result for the following stage, orchestrated by `ObligationPipeline` (`backend/engine/pipeline.py`). This separation is the central architectural constraint.

Around the engine:

- `backend/services/engine_service.py` — `EngineService` is a thin, dependency-injectable coordination layer that owns the pipeline instance and validates input before running it. Routes and the agent depend on this service rather than instantiating `ObligationPipeline` directly.
- `backend/agent/agent.py` — `ObligationAgent` is the custom agent. It composes `EngineService` with `RiskExplanationSkill` to produce narrative, plain-language output on top of the raw pipeline result.
- `backend/agent/skills/risk_explanation_skill.py` — `RiskExplanationSkill` is the custom skill. It only reads the pipeline's typed output; it never re-derives clauses, dates, or risk scores.
- `backend/api/` — FastAPI app (`app.py`), routes (`routes.py`), and request/response models (`models.py`). Routes are intentionally thin: they validate the request, call the service or agent via `Depends`, and return the result.

There is no database, queue, background worker, or authentication layer in this delivery — every request is processed synchronously and statelessly.

## Frontend architecture

The frontend is a Next.js 16 App Router application (`app/`, `components/`, `lib/`). `lib/api.ts` is the single client-side module that talks to the backend (`POST /analyze`, `POST /agent/analyze`, `GET /health`) via `NEXT_PUBLIC_API_URL`. The dashboard (`app/page.tsx`) renders either illustrative demo data (`lib/data.ts`) or a live analysis result returned by the backend, via the "Upload contract" flow (`components/dashboard/upload-contract-modal.tsx` and `components/dashboard/contract-analysis.tsx`). The frontend never re-implements detection, extraction, date resolution, or risk-scoring logic — it only renders what the backend returns.

## API layer

Implemented routes, served by `backend/api/app.py`:

| Method | Path | Description |
|---|---|---|
| GET | `/` | Service metadata / liveness. |
| GET | `/health` | Health check used by the frontend Settings panel. |
| POST | `/analyze` | Runs raw pipeline analysis. Body: `{"text": string}`. Returns a `PipelineResult` (`summary`, `obligations`). |
| POST | `/agent/analyze` | Runs the custom agent (pipeline + `RiskExplanationSkill`). Returns `{"summary", "obligations", "insights"}`. |

CORS is enabled (`CORSMiddleware`) for the Next.js dev origins (`http://localhost:3000`, `http://127.0.0.1:3000`), configurable via `CORS_ALLOW_ORIGINS` in `.env`. Empty or invalid request text returns `422` with a validation/error detail rather than a `500`.

## Future LLM integration

LLM support can be added as an optional, replaceable capability inside an appropriate stage—most plausibly obligation detection or information extraction—without merging stages. Any such integration should:

- retain the original clause and deterministic metadata as provenance;
- validate model output against the pipeline's data contracts;
- make failures and confidence observable;
- support a non-LLM fallback where the product requires it;
- avoid allowing a model response to bypass date resolution, risk scoring, or dashboard assembly.

## Deployment architecture

No deployment configuration is present. The architecture supports a deployment shape in which a Python application hosts or runs the engine and a separately deployed frontend, if one exists, retrieves dashboard-ready output through an API. Actual infrastructure, hosting provider, database, secrets management, and CI/CD deployment steps must be documented from the implemented project rather than assumed.

## Design decisions

| Decision | Rationale |
|---|---|
| Keep six separate stages | Clear responsibilities, testability, and traceable processing. |
| Keep the Python engine modular | Preserves the stated project core and limits coupling. |
| Make Dashboard Assembly the presentation boundary | Keeps business processing out of the UI layer. |
| Do not assume unspecified infrastructure | Documentation should reflect the repository, not aspirational implementation. |
| Treat LLMs as optional stage-level integrations | Enables future capability without losing control of the pipeline. |

## Scalability considerations

- Keep stages stateless where practical so independent processing workers can be introduced later.
- Define explicit, serializable inputs and outputs at every stage to support testing, observability, and asynchronous execution if needed.
- Preserve clause and document identifiers to support traceability, retries, and incremental processing.
- Measure per-stage latency and error rates before optimizing the full pipeline.
- Keep the risk-scoring contract separate from presentation so dashboard needs do not force engine rewrites.
- Introduce persistence, caching, queues, or distributed execution only when evidenced by workload needs and the implemented system design.
