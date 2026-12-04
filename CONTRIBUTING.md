# Contributing to TraceGuard

Read the [project documents](docs/00-README.md) in order. Use the diagram transcriptions and document 05 §4.3 for authorization. Record specification discrepancies in [CONFLICTS.md](CONFLICTS.md) and track work in [PLAN.md](PLAN.md).

| Area | Location |
| --- | --- |
| React screens, shared components, styles and API client | frontend/src/ |
| FastAPI routes, domain services and PostgreSQL access | backend/app/ |
| Schema migrations, pytest tests and evaluation tools | backend/migrations/, backend/tests/, backend/tools/ |
| Capstone design and evaluation reports | docs/ |

- Use snake_case for Python, PostgreSQL and API fields, PascalCase for Python classes and React components, and camelCase for JavaScript variables.
- Use typed FastAPI contracts and enforce organization and role scope on the server. Test denied API requests as well as role-specific UI behavior.
- Use positive integer saleable-pack quantities. Each serialized movement links one distinct eligible serial per pack. Batch-only movements have no serial links.
- Preserve committed custody and audit records. Add linked reversal records for corrections. Keep related writes atomic and account for retries and concurrent movements.
- Keep rule findings separate from anomaly alerts. Warehouse users receive capture validation. Auditors have read-only business access.
- Label test identifiers and synthetic data. Hash passwords and keep secrets out of source, fixtures and logs. Record unfinished behavior in [STUBS.md](STUBS.md).
- Reuse shared UI components and design tokens from frontend/src/components/ and frontend/src/styles/.

Verify each change through its normal entry point and run the relevant automated tests. Include requirement IDs in related commits and record results and limitations in [TRACEABILITY.md](TRACEABILITY.md). Track setup tasks in [HUMAN_TASKS.md](HUMAN_TASKS.md).
