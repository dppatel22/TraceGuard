# TraceGuard

TraceGuard is a university prototype for internal pharmaceutical traceability and compliance readiness using synthetic business data. See [the project plan](PLAN.md) and [source documents](docs/00-README.md).

Partial receipts are future work. Each dispatch is paired with at most one full matching receipt.

Keep evaluation evidence and the evaluation environment through submission and marking. Remove the evaluation environment after marking.

## M01 local commands

From the repository root, open PowerShell and run these commands after Python 3.12 and the local databases are available. Use [HT07](HUMAN_TASKS.md#ht07--configure-a-local-database-if-automatic-provisioning-is-unavailable) if the database has not been provisioned.

```powershell
Set-Location backend
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-test.txt
.\.venv\Scripts\python.exe -m app.db.migrate
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe -m app.services.access
.\.venv\Scripts\python.exe -m uvicorn app.main:create_app --factory
```

The bootstrap command prompts for an organization, username and password. Open http://127.0.0.1:8000/health to check readiness or http://127.0.0.1:8000/docs to exercise the API.

## Generate the synthetic evaluation dataset

From backend, install the analytics dependencies and choose a new output directory. The CLI writes only synthesized organizations, stock and movements. Anomaly labels and invalid rule fixtures are separate files.

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements-analytics.txt
.\.venv\Scripts\python.exe -m tools.synthetic --seed 42 --batches 300 --output evaluation-data
```

The normal generator uses opening quantities of 45–80 saleable packs, outbound quantities of 8–22 packs, and a 90-minute receipt interval. Its flagged scenarios are deliberately injected for capstone evaluation.

## Evaluate or score unusual activity

Run these commands from backend after installing requirements-analytics.txt. The evaluation command uses fixed seeded synthetic data and writes held-out metrics and a quantity baseline. The scoring command evaluates committed dispatches and reversals for one organization. Replace ORGANIZATION_UUID with the organization ID returned by GET /api/auth/me. Run the job with server-side database access.

```powershell
.\.venv\Scripts\python.exe -m tools.score --report isolation-forest.json
.\.venv\Scripts\python.exe -m tools.score --organisation-id ORGANIZATION_UUID
```

Run scoring again after recording movements. Re-running the same model version does not duplicate scores or alerts. The reported metrics describe injected synthetic scenarios. Alerts mark unusual activity for human review.

In a second PowerShell terminal, start the browser interface from the repository root. Open http://localhost:5173 and sign in with the account created by the bootstrap command.

```powershell
Set-Location frontend
npm.cmd ci
npm.cmd run dev
```

## Deployment and recovery

Follow [HUMAN_TASKS.md](HUMAN_TASKS.md) for the Git repository, Render API/database, first administrator and Vercel configuration. The hosted API accepts browser requests from the configured HTTPS Vercel origin. Backend credentials belong in the Render service environment. The Vercel frontend variable contains the public API URL.

For a local PostgreSQL restore exercise, back up a disposable synthetic database with `pg_dump -Fc`. Create a separate empty database with `createdb`, run `pg_restore --exit-on-error` into that database, then compare custody, audit and migration counts against the original. Use private database credentials, store archives in an access-restricted location, and keep the original database available during the exercise. For managed recovery, use the hosting dashboard or an isolated logical restore as your database plan permits. [Render PostgreSQL backups and recovery](https://render.com/docs/postgresql-backups)

After submission and marking, remove the evaluation deployment and database from their dashboards. Retain required submission evidence until marking is complete.

## Local walkthrough with Supabase PostgreSQL

Follow the [Supabase setup guide](docs/supabase-local-setup.md) to run TraceGuard on your PC and create your first sign-in before publishing the repository.
