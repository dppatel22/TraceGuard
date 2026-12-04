# Implementation traceability

Add a row when a milestone produces verified implementation and test evidence. Use repository-relative file paths and test names or report references.

| Requirement ID | Implementation files | Test files and cases | Verification evidence |
| --- | --- | --- | --- |
| FR01 | backend/app/api/access.py, backend/migrations/001_access.sql | backend/tests/test_access.py | Five-role scoping and account isolation verified in M01 |
| FR02 | backend/app/api/access.py, backend/app/services/access.py | backend/tests/test_access.py | Create, assign role, deactivate |
| NFR01 | backend/app/api/access.py, backend/app/services/access.py | backend/tests/test_access.py | Argon2id, session checks, throttling and API denials |
| NFR06 | backend/app/db/migrate.py, backend/app/main.py | backend/tests/test_access.py | Local migration and live health verified. Hosted recovery remains M11 |
| NFR07 | backend/app/api/access.py, backend/app/services/access.py | backend/tests/test_access.py | Access and audit responsibilities verified in M01 |
| NFR09 | backend/app/services/access.py, backend/migrations/001_access.sql | backend/tests/test_access.py | Account change audit and secret redaction verified in M01 |
| P02 | backend/app/services/access.py, backend/app/api/access.py | backend/tests/test_access.py | Account scope only. Domain records follow in later slices |
| FR01 | frontend/src/main.jsx, frontend/src/api/client.js | frontend/src/api/client.test.js | Browser sign-in and role-based workspace |
| FR02 | frontend/src/features/Accounts.jsx | frontend/src/api/client.test.js | Chrome account create, role change and deactivation with the live API |
| NFR04 | frontend/src/styles/system.css, frontend/src/components/Workspace.jsx, frontend/src/features/SignIn.jsx | Chrome walkthrough | Keyboard entry, feedback and desktop/mobile layouts |
| NFR08 | frontend/src/api/client.js, backend/app/main.py | frontend/src/api/client.test.js | Two client tests, Vite production build and Chrome live API check |
| FR03 | backend/app/api/stock.py, frontend/src/features/Stock.jsx | backend/tests/test_stock.py | Quality writes, Compliance reads, Warehouse uses scoped selectors |
| FR04 | backend/app/api/stock.py, backend/migrations/002_master_stock.sql | backend/tests/test_stock.py | Batch and serial creation and duplicate rejection |
| FR05 | backend/app/services/identifiers.py, frontend/src/features/Stock.jsx | backend/tests/test_identifiers.py, backend/tests/test_stock.py | Browser capture and test label validation |
| P01 | backend/app/services/identifiers.py, frontend/src/features/Stock.jsx | backend/tests/test_identifiers.py, backend/tests/test_stock.py | Independent decoding confirmed GS1 DataMatrix and GS1-128 |
| FR06 | backend/app/api/custody.py, frontend/src/features/Custody.jsx | backend/tests/test_stock.py | Both movement modes, idempotent retry and browser capture |
| FR07 | backend/app/api/custody.py, backend/migrations/003_custody.sql | backend/tests/test_stock.py, backend/tests/test_custody_rules.py | Mode, quantity and serial checks; matching full receipt |
| FR08 | backend/app/services/custody.py, backend/migrations/003_custody.sql | backend/tests/test_stock.py | Linked reversal, preserved originals, dependent-event guard and database mutation denial |
| FR11 | backend/app/services/custody_rules.py, backend/app/api/custody.py | backend/tests/test_custody_rules.py, backend/tests/test_stock.py | Precommit deterministic rejection and persisted attempt findings |
| NFR03 | backend/migrations/003_custody.sql, backend/app/api/custody.py | backend/tests/test_stock.py | Append-only mutation denial, concurrency and rollback |
| P04 | backend/app/api/custody.py, backend/app/services/custody_rules.py | backend/tests/test_custody_rules.py, backend/tests/test_stock.py | Precommit gates and rejected attempt evidence |
| FR11 | backend/app/api/findings.py, frontend/src/features/Findings.jsx | backend/tests/test_stock.py | Quality and Compliance review access; rejected attempt evidence and Warehouse denial |
| NFR09 | backend/app/api/findings.py | backend/tests/test_stock.py | Evidence reads pass through scoped audit writer |
| FR09 | backend/app/api/trace.py, backend/app/services/trace.py, frontend/src/features/Trace.jsx | backend/tests/test_trace.py, backend/tests/test_stock.py | Both directions, branches, pack filter and reversed evidence |
| FR10 | backend/app/api/trace.py, backend/migrations/004_trace_cases.sql | backend/tests/test_stock.py | Role checks, exact serial links, stored trace snapshot, closure and no custody change |
| P03 | frontend/src/components/CustodyNetwork.jsx, backend/app/services/trace.py | backend/tests/test_trace.py | Directed graph projected from ordered PostgreSQL evidence |
| S01 | backend/tools/synthetic.py | backend/tests/test_synthetic.py | Fixed-seed replay and CLI verified with 60 batches, 270 custody events and 12 labels |
| S02 | backend/tools/synthetic.py, README.md | backend/tests/test_synthetic.py | Synthetic provenance and separate evaluation fixtures |
| FR12 | backend/tools/score.py, backend/app/services/anomaly.py, backend/migrations/005_anomaly.sql | backend/tests/test_anomaly.py, backend/tests/test_stock.py | Triggered scoring, idempotent retry, and alert review labeling |
| FR13 | backend/app/api/alerts.py, frontend/src/features/Alerts.jsx | backend/tests/test_stock.py | Quality and Compliance review; Warehouse denied; Auditor read-only |
| P05 | backend/app/services/anomaly.py, frontend/src/features/Alerts.jsx | backend/tests/test_anomaly.py, backend/tests/test_stock.py | Causal features shown with evidence and investigation outcome |
| E01 | backend/tools/score.py, docs/evaluation/isolation-forest.json | backend/tests/test_anomaly.py | Held-out metrics and quantity baseline reproduced |
| FR14 | backend/app/api/readiness.py, backend/app/services/readiness.py, backend/migrations/006_readiness.sql | backend/tests/test_readiness.py, backend/tests/test_stock.py | Four states, role scope, evidence and historical versions |
| P06 | frontend/src/features/Readiness.jsx, backend/tools/catalogue.py | backend/tests/test_stock.py | Live illustrative matrix with unverified phase and seedable provenance |
| FR15 | backend/app/api/audit_history.py, frontend/src/features/Audit.jsx, frontend/src/features/Stock.jsx | backend/tests/test_stock.py | Custody, trace, findings, anomaly, readiness and audit reads permitted. Business writes denied |
| NFR09 | backend/app/api/audit_history.py, backend/migrations/007_audit_index.sql | backend/tests/test_stock.py | Audited read access and scoped older entries |
| NFR02 | backend/app/main.py, backend/.env.example, frontend/vercel.json | backend/tests/test_hardening.py | Local CORS and response headers verified. Hosted HTTPS pending |
| NFR04 | frontend/src/components/Workspace.jsx, docs/evaluation/local-walkthrough.json | Chrome and Edge walkthroughs | Keyboard entry and 390px workflow exercised |
| NFR05 | backend/tools/performance.py, docs/evaluation/local-performance.json | Fixed-size loopback HTTP benchmark | 640 requests, zero errors, plus scoring throughput |
| NFR06 | backend/app/db/migrate.py, backend/app/main.py, README.md | Local backup and restore exercise | Custody, audit and migration counts matched. Managed recovery pending |
| NFR08 | backend/app/main.py, frontend/src/api/client.js, frontend/vercel.json | backend/tests/test_hardening.py, frontend/src/api/client.test.js | Chrome and Edge desktop/mobile-width checks, local contract tests |
| E02 | docs/evaluation/local-verification.md, docs/evaluation/local-walkthrough.json, docs/evaluation/local-performance.json | Backend suite, frontend suite, compatibility, dependency checks and local recovery | Local evaluation evidence recorded. Hosted verification pending |
| D01 | HUMAN_TASKS.md, frontend/vercel.json, backend/app/db/migrate.py | Hosted health, preflight, sign-in and recovery | Pending owner Git, Render, Vercel and hosted account setup |
| S03 | README.md, backend/app/api/trace.py, frontend/src/features/Alerts.jsx, frontend/src/features/Readiness.jsx | backend/tests/test_stock.py | Internal cases, unusual activity and illustrative readiness verified with synthetic data |
