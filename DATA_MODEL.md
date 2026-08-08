# Data Model

## Scope and source of truth

The Python source models in `backend/engine/models.py` are the source of
truth for exact field names, types, optionality, and validation rules.
This document mirrors them; if the two ever disagree, the source wins.

Every model retains enough provenance to connect a result back to its
source clause: `Obligation.clause` is never overwritten by later stages.

## Model flow

```mermaid
flowchart LR
    Input["Raw text (str)"] --> Clauses["list[str] (clauses)"]
    Clauses --> Candidates["list[Obligation] (clause only)"]
    Candidates --> Extracted["list[Obligation] (+ actor, action, description)"]
    Extracted --> Dated["list[Obligation] (+ due_date)"]
    Dated --> Risked["list[Obligation] (+ risk_score)"]
    Risked --> Dashboard["PipelineResult (summary + obligations)"]
```

## Source input

Raw contract text (`str`), supplied via `AnalyzeRequest.text` over the
API, or directly to `ObligationPipeline.run(text)` / `EngineService.analyze(text)`
in code. There is no separate source-document model in this delivery --
the pipeline is stateless and processes one text blob per call.

## Segmented clause

Produced by Clause Segmentation (`backend/engine/stages/segmentation.py`).
Output type: `list[str]`. Each entry is one sentence-like unit, split on
`.` and stripped of surrounding whitespace; empty fragments are dropped.
There is no separate `Clause` record at this stage -- the string itself
carries forward as `Obligation.clause` from Obligation Detection onward.

## `Obligation` (`backend/engine/models.py`)

The single record type that flows through Detection, Extraction, Date
Resolution, and Risk Scoring, gaining fields at each stage:

| Field | Type | Set by stage | Description |
|---|---|---|---|
| `clause` | `str` | Detection | The original clause text. Never mutated by later stages. |
| `actor` | `str \| None` | Extraction | The party inferred to hold the obligation, when a leading `"<Actor> shall/must/..."` pattern matches. |
| `action` | `str \| None` | Extraction | The text following the obligation keyword (what the actor must do). |
| `description` | `str \| None` | Extraction | The clause text with trailing punctuation stripped. |
| `due_date` | `str \| None` | Date Resolution | The raw matched date expression (absolute date or a relative window such as `"within 14 days"`). `None` if no supported pattern matches. |
| `risk_score` | `float \| None` | Risk Scoring | `0.9` for relative windows (e.g. "within N days/months"), `0.7` for resolved absolute dates, `0.4` when no due date was found. |

## `PipelineResult` (`backend/engine/models.py`)

Produced by Dashboard Assembly (`backend/engine/stages/dashboard.py`).
This is the object returned by `ObligationPipeline.run()`, `EngineService.analyze()`,
and serialized as the body of `POST /analyze`.

| Field | Type | Description |
|---|---|---|
| `summary` | `dict` | `{"total_obligations": int, "high_risk": int, "medium_risk": int, "low_risk": int}`. High = `risk_score >= 0.8`, medium = `0.5 <= risk_score < 0.8`, low = `risk_score < 0.5`. |
| `obligations` | `list[Obligation]` | The fully processed obligations, in source order. |

## Agent / skill response shape

`POST /agent/analyze` (via `ObligationAgent.analyze_with_explanation`)
returns a plain dict, not a `PipelineResult`, because it layers the
skill's derived output on top:

```json
{
  "summary": { "total_obligations": 3, "high_risk": 1, "medium_risk": 2, "low_risk": 0 },
  "obligations": [ { "clause": "...", "actor": "...", "action": "...", "description": "...", "due_date": "...", "risk_score": 0.9 } ],
  "insights": {
    "headline": "3 obligation(s) detected. 1 of them are high risk and need immediate attention.",
    "obligations": [ { "clause": "...", "risk_score": 0.9, "explanation": "..." } ]
  }
}
```

`insights` is produced entirely by `RiskExplanationSkill.summarize()` and
is derived data -- it is never persisted or treated as a new source of
truth for risk scores.

## Cross-cutting model principles

- **Provenance:** every derived field traces back to `Obligation.clause`, which is never overwritten.
- **Immutability of scope:** each stage only adds fields to the same `Obligation` record; it does not invent new obligations or discard the clause.
- **Explicit uncertainty:** unresolved fields (`actor`, `action`, `due_date`) are `None`, never guessed or defaulted to a placeholder string.
- **Serializable boundaries:** every model is a Pydantic `BaseModel`, so it serializes identically for tests, logs, and the API without extra mapping code.
- **Schema ownership:** `backend/engine/models.py` is the only place these types are defined; this document explains their flow and must be kept in sync with it.
