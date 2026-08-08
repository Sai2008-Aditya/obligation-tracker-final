# Contributor and AI Agent Guide

## Repository overview

This project is an AI-powered Legal Obligation Tracker. It converts legal documents into actionable workflows through a modular, six-stage processing pipeline:

1. Clause Segmentation
2. Obligation Detection
3. Information Extraction
4. Date Resolution
5. Risk Scoring
6. Dashboard Assembly

Each stage is intentionally independent and communicates only through typed models. This boundary is a core architectural constraint: it makes processing traceable, supports isolated testing, and enables stages to evolve without rewriting the entire engine.

## Engineering principles

- Never merge pipeline stages.
- Preserve separation of concerns.
- Every stage should expose a single public interface.
- Business logic belongs in the engine, not the frontend or API layer.
- The frontend communicates only with backend APIs.
- The backend wraps the engine but does not duplicate business logic.
- Prefer dependency injection for services, stage dependencies, and integrations.
- Use configuration objects rather than hardcoded values.
- Preserve backward compatibility of Pydantic models whenever possible.
- Keep provenance from each dashboard result to its source clause and upstream pipeline records.

## Pipeline boundaries

| Stage | Responsibility | Must not own |
|---|---|---|
| Clause Segmentation | Split source material into processable clauses. | Obligation classification, extraction, dates, risk, or presentation. |
| Obligation Detection | Identify candidate obligation clauses. | Full fact extraction, date resolution, risk, or presentation. |
| Information Extraction | Extract structured facts from candidates. | Date normalization, risk scoring, or dashboard formatting. |
| Date Resolution | Interpret and normalize available temporal information. | Detection, new fact invention, risk, or presentation. |
| Risk Scoring | Assess risk from the preceding stage output. | Clause processing, extraction, or UI composition. |
| Dashboard Assembly | Produce dashboard-ready results. | Business-rule duplication from earlier stages. |

## Repository structure

Keep the existing repository layout intact. The currently visible top-level organization is:

```text
.
├── AGENTS.md                 # This guide for contributors and coding agents
├── README.md                 # Project overview and user-facing guidance
├── docs/                     # Architecture, pipeline, and data-model documentation
├── outputs/                  # User-facing generated deliverables, when applicable
└── work/                     # Intermediate local work and scratch artifacts
```

Purpose of major areas:

- `docs/`: canonical high-level project documentation. Keep it aligned with implemented behavior.
- `outputs/`: generated deliverables intended for users; do not treat it as application source.
- `work/`: temporary or intermediate working material; do not place durable production modules here.
- Engine, frontend, API, and test directories: preserve their existing locations when present. Do not move, rename, or reorganize them as part of feature work unless an explicitly approved architectural change requires it.

## Coding standards

### Python

- Target Python 3.12+.
- Use Pydantic v2 for typed data models and validation.
- Type hints are required for public and internal code.
- Prefer small, focused functions with a single purpose.
- Add docstrings to public methods, classes, and module-level interfaces.
- Do not use wildcard imports.
- Format code with Black.
- Use Ruff linting where it is configured or applicable.
- Keep Pydantic model changes additive and backward compatible whenever practical. If a breaking change is unavoidable, document it and provide an explicit migration path.

### TypeScript

- Enable and respect strict mode.
- Use functional React components.
- Do not duplicate state; derive values where possible.
- Extract reusable behavior into hooks when it has more than one consumer or a clear lifecycle boundary.
- Type all API responses and keep client contracts aligned with backend models.
- Keep frontend concerns in the frontend; do not reproduce engine business rules in components or hooks.

## Testing requirements

Every new feature must include tests appropriate to its risk and scope.

Minimum expectations:

- Add or update unit tests for changed business logic and models.
- Add integration tests when a change crosses engine stages, API boundaries, persistence boundaries, or external integrations.
- Ensure all existing tests continue to pass.
- Test pipeline stages independently before relying on end-to-end behavior.
- Include representative edge cases for ambiguous text, missing information, and unresolved dates where relevant.

## Documentation requirements

When introducing functionality, update the applicable documentation in the same change:

- Update `README.md` for user-facing behavior, setup, or workflow changes.
- Update `docs/ARCHITECTURE.md` when architecture or component responsibilities change.
- Update `docs/PIPELINE.md` when a pipeline stage contract or processing behavior changes.
- Update `docs/DATA_MODEL.md` when a model, field, validation rule, or model-flow contract changes.

Documentation must reflect implemented behavior. Do not describe planned or assumed functionality as complete.

## AI agent rules

AI coding agents must:

- Preserve the modular architecture and the six-stage pipeline.
- Avoid rewriting existing stages unless explicitly instructed.
- Avoid moving business logic into API routes, controllers, or frontend code.
- Avoid unnecessary refactoring, renaming, relocation, or dependency churn.
- Generate production-quality, typed, tested code appropriate to the existing project conventions.
- Explain material architectural decisions and trade-offs in the change summary.
- Never fabricate functionality, configuration, API routes, model fields, tests, dependencies, or infrastructure that does not exist.
- Inspect relevant code and tests before changing it; make the smallest coherent change needed.
- Preserve compatibility at externally consumed boundaries whenever possible.

## Commit guidelines

Use Conventional Commit-style messages with a concise imperative summary. Common prefixes include:

- `feat:` new user-visible capability
- `fix:` defect correction
- `docs:` documentation-only change
- `refactor:` behavior-preserving code restructuring
- `test:` test additions or corrections
- `ci:` continuous-integration configuration

Examples:

```text
feat: add date-resolution confidence metadata
fix: preserve clause provenance during extraction
docs: document risk scoring contract
test: cover ambiguous deadline handling
ci: run Python checks on pull requests
```

## Pull request checklist

Before requesting review, confirm:

- [ ] Tests pass locally and all existing tests continue to pass.
- [ ] Relevant unit and, where appropriate, integration tests were added or updated.
- [ ] Documentation is updated for the change.
- [ ] The six-stage architecture and stage boundaries are preserved.
- [ ] No business logic is duplicated across engine, API, and frontend layers.
- [ ] No breaking API or Pydantic model changes were introduced, or a documented migration path exists.
- [ ] Configuration is injected or configured rather than hardcoded.
- [ ] Code is formatted, linted, typed, and reviewed.
- [ ] The change is focused and avoids unrelated refactoring.
