# Owner tasks

HT01 is complete. HT07 covers local PostgreSQL. Paths, keys and verification commands below define the proposed Stage 2 setup and will be checked against the delivered application before use. Keep credentials in the named local files, your password manager, or host dashboard fields.

## HT01 — Resolve decisions and approve the plan

**Status:** Complete on 2026-11-19. **Blocks:** None.

1. Read [CONFLICTS.md](CONFLICTS.md) and reply in this chat with your choices for C10–C16 and C20. You can accept the proposed resolutions by ID.
2. Read [PLAN.md](PLAN.md). Reply with any changes or explicitly approve it.
3. Keep any purchase, publication or repository-access choices for the corresponding setup steps below.

## HT02 — Provide the initial local admin credentials

**Status:** Optional for owner local sign-in. **Blocks:** Your local demo login only. Verification used isolated synthetic accounts.

1. Complete the local setup in [README.md](README.md#m01-local-commands), then open PowerShell at the repository root.
2. Generate a unique password in your password manager. Choose a login and the name of the synthetic organization.
3. From backend, run `.\.venv\Scripts\python.exe -m app.services.access`. Enter the organization and login at the prompts. Paste the password into the hidden prompt and keep it in your password manager.
4. Open the local frontend after M02 and use the login and password on its sign-in page. Use Organization Admin to create authorized demonstration accounts.

## HT03 — Authorize repository access and hosting accounts

**Status:** Awaiting owner. **Blocks:** M11 hosted setup. The local repository has no Git remote.

1. Sign in to your university-approved Git provider. Create or select an empty private TraceGuard repository. Copy its HTTPS clone URL. From the local repository root, run the following, replacing YOUR_REPOSITORY_URL with the copied URL. Complete your Git provider sign-in prompt if it appears.

   ```powershell
   git remote add origin YOUR_REPOSITORY_URL
   git push -u origin main
   ```

   Share the repository URL and deploy branch after publishing the project files.
2. Sign in to Render and Vercel with an account you control. Select the intended workspaces and grant each Git integration access to the TraceGuard repository.
3. Confirm the hosting budget and choose plans that cover the evaluation period. Report the selected workspaces and branch without sharing passwords or tokens. The documented stack requires no external API keys.

## HT04 — Create Render Postgres and the FastAPI service

**Status:** Pending HT03. **Blocks:** M11 hosted API and database.

1. Open the Render dashboard and choose **New → Postgres**. Name it `traceguard-db`, select your workspace and region, and choose the approved plan. Create it and wait for it to become available.
2. Open the database's connection details and copy the **Internal Database URL**.
3. Choose **New → Web Service**. Select the TraceGuard repository and approved branch. Use the same workspace and region as Postgres. Set root directory to `backend`, runtime to Python, build command to `pip install -r requirements.txt -r requirements-analytics.txt`, start command to `python -m app.db.migrate && uvicorn app.main:create_app --factory --host 0.0.0.0 --port $PORT`, and health path to `/health`.
4. In the service's **Environment** settings paste the internal URL as `DATABASE_URL`. Set `PYTHON_VERSION` to `3.12.14`. Migrations run during startup. The app uses opaque random sessions and does not need an application signing key. Keep hosted admin credentials distinct from local ones.
5. Deploy and open the service URL with `/health` appended. Share the public HTTPS base URL in this chat.
6. Bootstrap the hosted admin using HT08 before you try to sign in. [Render Postgres setup](https://render.com/docs/postgresql-creating-connecting) · [Render FastAPI setup](https://render.com/docs/deploy-fastapi) · [Render environment settings](https://render.com/docs/configure-environment-variables)

## HT05 — Create the Vercel project and connect the browser to the API

**Status:** Pending HT04. **Blocks:** M11 hosted end-to-end verification.

1. In Vercel, create a project by importing the authorized TraceGuard repository. Select the approved branch, set root directory to `frontend` and choose Vite. Use `npm run build` and output directory `dist`.
2. Add `VITE_API_BASE_URL` under the project's environment variables. Paste the Render HTTPS base URL from HT04 and deploy.
3. Copy the resulting Vercel HTTPS origin, with no trailing slash. In Render's service environment settings paste it as `FRONTEND_URL`, save and deploy.
4. Open the Vercel URL and sign in using the hosted demo admin created through HT04. Share the public Vercel URL in this chat. [Vite on Vercel](https://vercel.com/docs/frameworks/frontend/vite) · [Render service configuration](https://render.com/docs/multi-service-architecture)

## HT06 — Supply inputs that depend on your institution or organization

**Status:** No owner input needed for the approved synthetic scope. **Blocks:** None.

1. For M03, if you approve demonstrating officially allocated identifiers and have permission to use them, provide a redacted source or authorized sample through a workspace file and share the path. Synthetic test identifiers suffice for a synthetic-only build.
2. For M09, if your lecturer supplied a specific PPB/KHPTA document or required phase mapping, place that source in the workspace and share the path and relevant pages. The approved initial catalogue is illustrative and phase mapping is unverified.
3. For M11, give the university's retention or demo access conditions, if any, in this chat. Confirm before any paid hosting upgrade or disposal of the evaluation database.
4. Report completed task IDs. The milestone handoff will supply the verified rerun commands for the delivered revision.

## HT07 — Configure a local database if automatic provisioning is unavailable

**Status:** Verified with a disposable local PostgreSQL cluster. **Blocks:** Local verification on a machine that has no configured local database.

1. Open SQL Shell (psql) from the Start menu. Press Enter for server, database and port defaults. Sign in as postgres with the password you chose at installation.
2. Paste the following lines one at a time. The password command prompts for a password twice. Use a unique one and save it privately.

   ```sql
   CREATE ROLE traceguard_dev LOGIN;
   \password traceguard_dev
   CREATE DATABASE traceguard_dev OWNER traceguard_dev;
   CREATE DATABASE traceguard_test OWNER traceguard_dev;
   ```

3. Copy backend/.env.example to backend/.env. Replace USER and PASSWORD in DATABASE_URL and TEST_DATABASE_URL with traceguard_dev and the URL-encoded password. Keep the two database names distinct. M01 uses random opaque sessions and needs no APP_SECRET or external API key.
4. From backend, run the migration, test and API commands listed in README.md when available. Report completion or a redacted error. Keep both URLs private.

## HT08 — Create the hosted synthetic admin and verify access

**Status:** Pending HT04. **Blocks:** Hosted sign-in and hosted M11 verification.

1. If you chose a Render service with Shell access, open the FastAPI service in Render, select **Shell**, and run `python -m app.services.access`. At the prompts enter a synthetic organization name, an admin username, and a unique password of at least 12 characters. The password prompt hides the value. Keep it in your password manager. [Render Shell access by plan](https://render.com/docs/ssh)
2. If your service has no Shell access, use the local bootstrap command against the hosted database once. In Render PostgreSQL's network access settings, allow only your current public IP. Copy the **External Database URL** and include `sslmode=require` in its URL query when missing. From the repository root in PowerShell with the local backend environment installed, run the commands below. Paste the URL at the private prompt.

   ```powershell
   Set-Location backend
   $traceguardUrl = Read-Host 'Paste the Render External Database URL' -AsSecureString
   $env:DATABASE_URL = [System.Net.NetworkCredential]::new('', $traceguardUrl).Password
   try { .\.venv\Scripts\python.exe -m app.services.access }
   finally { Remove-Item Env:DATABASE_URL; Remove-Variable traceguardUrl }
   ```

   Remove the temporary database network allow rule after bootstrapping. [Render external connections](https://render.com/docs/postgresql-creating-connecting)
3. Complete HT05, sign in at the Vercel URL, and confirm that **User accounts** opens. Send only the Vercel and Render public HTTPS URLs and whether sign-in succeeded. Use Organization Admin to create any authorized demo accounts privately.

### Verify the hosted release after HT03, HT04, HT08 and HT05

In PowerShell, substitute your actual Render and Vercel URLs. The health response should be `{"status":"ok"}`. The matching preflight origin should be the Vercel URL.

```powershell
$traceguardApi = 'https://YOUR-API.onrender.com'
$traceguardWeb = 'https://YOUR-PROJECT.vercel.app'
Invoke-RestMethod "$traceguardApi/health"
$traceguardPreflight = Invoke-WebRequest -Method Options -Uri "$traceguardApi/api/auth/login" -Headers @{
    Origin = $traceguardWeb
    'Access-Control-Request-Method' = 'POST'
    'Access-Control-Request-Headers' = 'content-type'
}
$traceguardPreflight.Headers['Access-Control-Allow-Origin']
```

Open the Vercel URL, sign in using the hosted admin account, and verify that **User accounts** loads. Share the two public URLs and the verification results.
