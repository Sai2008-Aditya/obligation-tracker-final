# Obligation Processing Pipeline

## Overview

The Python obligation engine processes source material through six distinct stages. The stages are ordered and must not be merged:

1. Clause Segmentation
2. Obligation Detection
3. Information Extraction
4. Date Resolution
5. Risk Scoring
6. Dashboard Assembly

This structure makes the system easier to explain, test, debug, and evolve. A stage should perform its own responsibility and pass its output forward; it should not silently absorb responsibilities assigned to another stage.

```mermaid
flowchart LR
    A["Source text"] --> B["1. Clause Segmentation"]
    B --> C["2. Obligation Detection"]
    C --> D["3. Information Extraction"]
    D --> E["4. Date Resolution"]
    E --> F["5. Risk Scoring"]
    F --> G["6. Dashboard Assembly"]
```

## Stage 1: Clause Segmentation

### Purpose

Convert source material into the clause-level units that are evaluated by the rest of the engine.

### Input

Source text or clause-oriented material supplied to the engine.

### Output

An ordered set of segmented clauses, retaining source ordering and enough identifying information to trace later results back to their origin.

### Responsibilities

- Identify the unit of text that downstream stages should evaluate.
- Preserve source order and source context when available.
- Provide stable identifiers or provenance where supported by the implementation.

### Out of scope

- Deciding whether a clause contains an obligation.
- Extracting obligation attributes.
- Resolving dates or scoring risk.

## Stage 2: Obligation Detection

### Purpose

Determine which segmented clauses are candidate obligations.

### Input

Segmented clauses from Stage 1.

### Output

Candidate obligations linked to their source clauses, including whatever detection outcome or confidence the implementation provides.

### Responsibilities

- Evaluate obligation signals in each clause.
- Preserve the relationship to the original clause.
- Pass only the candidate obligation set and necessary context downstream.

### Out of scope

- Full structured fact extraction.
- Temporal interpretation.
- Risk computation.
- Dashboard formatting.

## Stage 3: Information Extraction

### Purpose

Turn candidate obligations into structured records by extracting the information explicitly available in their text.

### Input

Candidate obligations from Stage 2.

### Output

Obligation records enriched with extracted attributes. The exact schema belongs to the implemented Python models and is described conservatively in [DATA_MODEL.md](DATA_MODEL.md).

### Responsibilities

- Extract structured facts from detected obligation text.
- Preserve the raw or source-derived values needed by later interpretation stages.
- Keep provenance to the detected obligation and source clause.

### Out of scope

- Normalizing ambiguous dates beyond gathering the relevant information.
- Assigning risk.
- Building UI-specific output.

## Stage 4: Date Resolution

### Purpose

Interpret date- and time-related information captured during extraction into a consistent, usable representation where sufficient context exists.

### Input

Extracted obligation records from Stage 3.

### Output

Date-enriched obligation records. Unresolved, ambiguous, or absent temporal information should remain distinguishable from successfully resolved values.

### Responsibilities

- Resolve date-related values according to the engine's supported rules.
- Preserve the original temporal expression when possible.
- Explicitly represent unresolved or ambiguous date information.

### Out of scope

- Detecting new obligations.
- Inventing a date not supported by input and available context.
- Risk scoring or presentation shaping.

## Stage 5: Risk Scoring

### Purpose

Assess obligation risk using the information supplied by the previous stages.

### Input

Date-enriched obligation records from Stage 4.

### Output

Risk-enriched obligation records containing the score, category, explanation, or other risk representation provided by the implementation.

### Responsibilities

- Apply the project's risk-scoring logic consistently.
- Base the result on available structured and date-resolved information.
- Make the result traceable to the information used where the model supports it.

### Out of scope

- Re-segmenting or reclassifying clauses.
- Extracting unrelated data.
- Rendering dashboard components.

## Stage 6: Dashboard Assembly

### Purpose

Compose the processed obligation results into a dashboard-ready representation.

### Input

Risk-enriched obligation records from Stage 5.

### Output

A dashboard model or presentation payload suitable for a consumer such as a UI or API response.

### Responsibilities

- Organize final obligation results for presentation.
- Preserve the information needed for a user to trace a dashboard item back through the pipeline.
- Keep assembly separate from detection, extraction, date interpretation, and risk logic.

### Out of scope

- Applying business rules that belong to earlier stages.
- Acting as a replacement for a frontend implementation.

## Pipeline contract principles

- **Explicit hand-offs:** every stage consumes the previous stage's result and creates the next result.
- **Traceability:** outputs should retain links to the originating clause.
- **No hidden stage merging:** adding a convenience call is acceptable; moving responsibilities across stage boundaries is not.
- **Failure transparency:** invalid or unresolved information should be represented explicitly rather than fabricated.
- **Testability:** each stage should be testable independently with controlled input and expected output.

## Extension guidance

New capabilities should be placed by responsibility. For example, improved clause parsing belongs in segmentation; a classifier belongs in detection; structured entity capture belongs in extraction; temporal normalization belongs in date resolution; policy changes belong in risk scoring; and UI-oriented grouping belongs in dashboard assembly. A future LLM integration should enhance a specific stage and conform to that stage's input/output contract.
