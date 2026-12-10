# TraceGuard

**Pharmaceutical traceability and recall support**

TraceGuard is a university capstone for tracking how medicine packs move between manufacturers, distributors, and pharmacies. It records who handled a batch, checks that dispatches and receipts reconcile, and helps a quality team trace affected stock during an internal investigation or recall.

[Run locally](#run-locally) · [How it works](#how-it-works) · [API and statistics](#api-and-statistics) · [Model evaluation](#model-evaluation) · [Deployment](#deployment)

## How it works

| Workflow | What TraceGuard does |
| --- | --- |
| Stock and identifiers | Records products, trading parties, locations, batches, and individual pack serials. Quantities are counts of saleable packs. Batch-only stock tracks quantities by lot. Serialized stock also tracks which individual packs moved. |
| Labels | Renders test pack identifiers in GS1 DataMatrix and test logistics identifiers in GS1-128. The labels are marked for testing and use no official GS1 assignments. |
| Chain of custody | A dispatch moves packs from the source into transit. Its receipt uses the dispatch **movement ID** and must match the full quantity and, for serialized stock, the same serials. A correction appends a reversal linked to the original **event ID**. The original entry remains visible. A physical return is a new dispatch and receipt in the opposite direction. |
| Rule findings | A deterministic rule can reject an invalid movement, such as a receipt for the wrong quantity, and save a finding with a rule code, attempt reference, and supporting evidence. |
| Trace and recall | Shows forward and backward custody for a batch or a selection of its serials. Opening an investigation or recall case saves the trace evidence and exact serial selection. Closing a case records a note. Cases have no stock effect. |
| Unusual activity | A manually run Isolation Forest job scores recorded dispatches and reversals using the custody history for context. Flagged activity appears in a separate review queue for authorized officers. |
| Readiness and audit | The readiness matrix evaluates illustrative checks against stored evidence and keeps an assessment history. The phase mapping is marked **unverified**. The audit history records who acted, when, and which record was involved. |

### Roles

| Role | Main tasks |
| --- | --- |
| Organization Admin | Create and manage accounts in the organization and view custody traces. |
| Quality Officer | Maintain products, trading parties, and locations. Investigate findings and alerts, manage recall cases, and assess readiness. |
| Warehouse Officer | Create batches and serials, work with test labels, record custody movements, and view custody traces. Anomaly alerts are restricted to Quality, Compliance, and Auditor roles. |
| Compliance Officer | Review evidence and anomaly alerts, manage cases, and run readiness assessments. |
| Auditor | Read stock, trace, findings, alerts, readiness evidence, and audit history. The API enforces read-only access to these records. |

### Architecture

```text
Browser                       API                           Database
React 18 + Vite (Vercel) --> FastAPI + Uvicorn (Render) --> PostgreSQL (Supabase)
                             Python + psycopg
```

React sends JSON over HTTP. FastAPI validates input with Pydantic, resolves the user's session, checks their role and organization, and runs SQL through psycopg. TraceGuard manages its own accounts. Passwords are hashed with Argon2. The browser receives an opaque bearer token, and PostgreSQL stores its SHA-256 hash with an eight-hour expiry. The PostgreSQL connection string stays on the backend. This setup uses Supabase for PostgreSQL and requires no Supabase API key.

The browser uses bwip-js to render barcodes. The optional analytics tools use NumPy, pandas, Faker, and scikit-learn. Tests use pytest and FastAPI's HTTP test client on the backend and Node's test runner on the frontend.

## Run locally

Use **Python 3.12**, **Node.js 22.12 or later**, and a PostgreSQL database. The commands below use PowerShell and start from the repository root.

### 1. Connect the backend to PostgreSQL

You can use a local PostgreSQL database or follow the [Supabase setup guide](docs/supabase-local-setup.md) to create a hosted development database. In either case, copy the backend configuration template once and open the copy in your editor.

```powershell
Set-Location backend
if (-not (Test-Path -LiteralPath .env)) { Copy-Item -LiteralPath .env.example -Destination .env }
```

Set `DATABASE_URL` in `backend/.env` to your PostgreSQL connection URI. For Supabase, use the dashboard's **Connect → Session pooler** URI with your URL-encoded password and `sslmode=require`. Keep `FRONTEND_URL=http://localhost:5173` for the local browser. Use `TEST_DATABASE_URL` only for a separate disposable test database, or remove that line until you run tests.

### 2. Initialize and start the API

From `backend/`, run these commands in order. Run the account bootstrap only when you need a new organization and its first admin.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m app.db.migrate
.\.venv\Scripts\python.exe -m app.services.access
.\.venv\Scripts\python.exe -m uvicorn app.main:create_app --factory
```

The migrations create the tables and initial readiness catalogue. The bootstrap prompts for an organization name, username, and password of 12–128 characters. Leave the API terminal open. [Database health check](http://localhost:8000/health) · [Interactive API docs](http://localhost:8000/docs)

### 3. Start the frontend and sign in

Open a second PowerShell window in the repository root.

```powershell
Set-Location frontend
npm.cmd ci
npm.cmd run dev -- --strictPort
```

Open the local web app and sign in with the admin account you just created. The frontend defaults to `http://localhost:8000`. To use another API URL, copy `frontend/.env.example` to `frontend/.env.local`, edit `VITE_API_BASE_URL` to the API origin without a trailing slash, and restart Vite. [Local web app](http://localhost:5173)

### First demo

1. As **Organization Admin**, create separate Quality, Warehouse, Compliance, and Auditor accounts.
2. As **Quality Officer**, add a test product, trading parties, and at least two locations.
3. As **Warehouse Officer**, register a batch at the source. For serialized stock, register the individual packs. Dispatch packs to the destination, then record a full matching receipt.
4. Open **Custody trace** to see the route and its event history. As **Quality Officer**, try opening a recall case for the batch or a selected pack, then view its saved evidence and close it with a note.
5. Review the **Rule findings**, **Readiness**, and **Audit** screens. To populate **Unusual activity**, run the scoring job below. Individual demo movements may or may not be flagged.

## API and statistics

FastAPI publishes Swagger UI at `/docs` and its schema at `/openapi.json`. TraceGuard currently exposes **separate operational endpoints**. There is no standalone statistics endpoint or dashboard. The model's precision, recall, and F1 come from a separate evaluation report.

For a local API walkthrough, send `POST /api/auth/login` in Swagger UI using your TraceGuard account. Copy the returned `token` into **Authorize**, then try a route allowed for your role. For example, a Quality Officer can call `GET /api/anomaly-alerts`. Outside Swagger UI, send the token in the `Authorization: Bearer <session-token>` header. [Interactive API docs](http://localhost:8000/docs)

| Endpoint | Response and database source |
| --- | --- |
| `GET /health` | Check that the API can query the `organisation` table. A database error returns HTTP 503. |
| `GET /api/auth/me` | Signed-in user ID, organization ID, role, username, and active state from `auth_session` joined to `app_user`. |
| `GET /api/batches` | The organization's batch records from `batch`, including the opening pack quantity recorded at registration. |
| `GET /api/batches/{batch_id}/custody` | Ordered history for a batch. Joins `movement` and `custody_event` and looks up the serial selection in `movement_serial`. Includes reversals so the full history stays visible. |
| `GET /api/trace/batches/{batch_id}` | Locations, custody legs, and events for a forward or backward trace. Supports an optional serial selection for serialized batches. |
| `GET /api/cases` | Internal case status, stored trace evidence, and saved serial selections from `recall_case` and `case_serial`. |
| `GET /api/rule-findings` | Rule codes, timestamps, references, and evidence from `rule_finding`. |
| `GET /api/anomaly-alerts` | Previously scored alerts, ordered by score. Joins `anomaly_alert` to `anomaly_score`, then to the event, movement, batch, and location records for display. |
| `GET /api/readiness` | Latest catalogue revision for each check, joined to the organization's latest assessment for that revision. Missing assessments appear as `not_evaluated`. |
| `GET /api/audit?before={entry_id}` | Up to 100 audit entries ordered newest first, joined to user records for actor names. Omit `before` for the first page. |

### How the backend retrieves those results

1. **Identify the organization.** The API hashes the supplied bearer token and uses it to find an active user with an unexpired session. The organization ID comes from that user record. The endpoint checks the user's role before querying business data.
2. **Run a scoped query.** The API connects to PostgreSQL through psycopg using `DATABASE_URL` and passes the organization ID as a SQL parameter. For example, the alerts query filters on `a.organisation_id = %s` and joins on organization, event, and model version to retrieve the matching score and feature values.
3. **Return records for the screen.** psycopg returns dictionaries, FastAPI serializes them to JSON, and React renders the result. On the Custody screen, React filters out reversed events and then matches receipts to their dispatch movement IDs to populate the **Dispatch reference** list. The backend independently validates the selected dispatch when a receipt is submitted.
4. **Calculate where needed.** For example, a readiness assessment uses SQL `count(*)` to compare registered serials with a serialized batch's recorded pack quantity. The service evaluates the evidence and saves a status and evidence snapshot. Later requests return the saved result. Neither reading an alert list nor loading the readiness matrix reruns Isolation Forest.

To calculate stock from the custody history, start with the opening pack quantity. Replay effective dispatches and receipts in order, moving packs first into transit and then to the receiving location. A reversal cancels its linked event for this calculation. Counting history rows alone gives the number of recorded events, including reversals.

See the handlers for [alerts](backend/app/api/alerts.py), [custody history](backend/app/services/custody.py), and [readiness assessment](backend/app/services/readiness.py).

## Model evaluation

Isolation Forest uses random splits to isolate unusual observations. TraceGuard's inputs include pack quantity, share of opening stock, recent dispatch and reversal counts, route frequency, time since receipt, time of day, and whether the event is a reversal. A flag prompts human review and is separate from a deterministic rule finding.

Run these commands from `backend/`. The generator writes synthetic records, anomaly labels, and rule fixtures as separate files under a new output directory. The report command creates an evaluation JSON file from a fixed seed without connecting to PostgreSQL.

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements-analytics.txt
.\.venv\Scripts\python.exe -m tools.synthetic --seed 42 --batches 300 --output evaluation-data
.\.venv\Scripts\python.exe -m tools.score --report evaluation-data/isolation-forest.json
```

The recorded evaluation used 210 training batches and 90 held-out batches. On 205 held-out events with 18 injected anomalies, Isolation Forest flagged 16 events and caught 4 of those anomalies. Precision was **0.250**, recall **0.222**, and F1 **0.235**. The quantity baseline caught 3 and had an F1 of **0.250**. These results describe the synthetic evaluation. [Full evaluation report](docs/evaluation/isolation-forest.json)

To score the committed events for a demo organization, use the `organisation_id` from `GET /api/auth/me`. Replace `ORGANIZATION_UUID` with that value before running the command. The job reads custody events, movements, and batches from PostgreSQL, computes features, and saves scores and any alerts. Repeating it with the same model version leaves existing scores and alerts in place.

```powershell
.\.venv\Scripts\python.exe -m tools.score --organisation-id ORGANIZATION_UUID
```

## Tests and build

Set `TEST_DATABASE_URL` in `backend/.env` to a **disposable PostgreSQL database** before running the backend suite. Tests run migrations and create records there. From `backend/`:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements-test.txt
.\.venv\Scripts\python.exe -m pytest -q
```

From `frontend/` after `npm.cmd ci`:

```powershell
npm.cmd test
npm.cmd run build
```

The [verification notes](docs/evaluation/local-verification.md) describe the recorded functional checks, performance run, and local restore exercise.

## Deployment

| Service | Configuration |
| --- | --- |
| Supabase | PostgreSQL database. Use the connection URI from the dashboard as a backend secret. |
| Render | Python Web Service with root directory `backend`. Build with `pip install -r requirements.txt -r requirements-analytics.txt`. Set the health check path to `/health`. |
| Vercel | Vite project with root directory `frontend`. Install with `npm ci`, build with `npm run build`, and publish `dist`. |

Use this Render start command to apply migrations before starting the API.

```sh
python -m app.db.migrate && uvicorn app.main:create_app --factory --host 0.0.0.0 --port $PORT
```

- In Render, set `DATABASE_URL` to the Supabase URI and `FRONTEND_URL` to the deployed Vercel HTTPS origin, without a trailing slash.
- In Vercel, set `VITE_API_BASE_URL` to the public Render HTTPS origin, without a trailing slash, and redeploy after changing it. Vite includes variables prefixed with `VITE_` in the browser bundle, so use this variable only for the public URL.
- Check `/health` on the deployed API, then sign in from the Vercel site with an account stored in the configured database. If it is a new database, run the bootstrap command once with access to that database.
- Keep real `.env` files, database URIs, passwords, and session tokens out of Git. The repository includes `.env.example` templates with placeholder values.

Use synthetic business data for the demo. Partial receipts are future work. The readiness catalogue is illustrative and cannot certify regulatory compliance. Keep the evaluation deployment and evidence through submission and marking, then remove the evaluation environment. Store any backup archives privately and verify a restore into an isolated database before relying on them.

[Render setup](https://render.com/docs/deploy-fastapi) · [Vercel Vite setup](https://vercel.com/docs/frameworks/frontend/vite) · [Supabase connection guide](https://supabase.com/docs/guides/database/connecting-to-postgres)

## Repository guide

| Path | Contents |
| --- | --- |
| [`backend/app/`](backend/app/) | FastAPI routes, database setup, and domain services |
| [`backend/migrations/`](backend/migrations/) | Versioned PostgreSQL schema and initial readiness catalogue |
| [`backend/tools/`](backend/tools/) | Synthetic data, scoring, performance, and catalogue utilities |
| [`frontend/src/`](frontend/src/) | React screens, API client, and shared styles |
| [`docs/`](docs/00-README.md) | Capstone documents, diagrams, and evaluation evidence |
| [`CONTRIBUTING.md`](CONTRIBUTING.md) | Project conventions |

[Requirements](REQUIREMENTS.md) · [Milestones](PLAN.md) · [Requirement coverage](TRACEABILITY.md)
