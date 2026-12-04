# Run TraceGuard locally with Supabase PostgreSQL

GitHub is unnecessary for this walkthrough. React and FastAPI run on your PC, and FastAPI connects to your Supabase database. TraceGuard manages its own accounts and roles. Keep the Supabase database password and connection string private.

## 1. Create the database project

1. Sign in to the [Supabase dashboard](https://supabase.com/dashboard) and choose **New project**.
2. Select your organization, enter **TraceGuard Demo**, choose a region, and set a unique database password. Save the password in your password manager and wait for provisioning.
3. From the project dashboard, open the **Data API** integration settings and switch **Enable Data API** off before creating TraceGuard tables. The app uses a direct PostgreSQL protocol connection from FastAPI and needs no Supabase API key. [Supabase Data API security](https://supabase.com/docs/guides/api/securing-your-api#disable-the-data-api)
4. Open **Connect**, choose **Session pooler**, and copy the PostgreSQL URI. Use the dashboard-provided host and username, including the project reference after `postgres.`, and port `5432`. This mode works over IPv4. [Supabase PostgreSQL connection guide](https://supabase.com/docs/guides/database/connecting-to-postgres)

## 2. Configure the backend

1. Open `E:\UNI\TraceGuard\backend\.env` in your editor. If it is missing, copy `backend/.env.example` to `backend/.env`. The workspace already has a local configuration, so keep a private copy if you want to switch back later.
2. Replace the entire `DATABASE_URL=` line using the copied URI. Replace `[YOUR-DATABASE-PASSWORD]` with the database password. If the password uses characters like `@`, `#` or `%`, URL-encode it first. Add `?sslmode=require` if the URI has no query string or `&sslmode=require` if it already has other parameters. Set an existing `sslmode` to `require` rather than repeating it.
3. Keep `FRONTEND_URL=http://localhost:5173`. Leave `TEST_DATABASE_URL` pointing to a separate disposable database or remove its line for this walkthrough. The Supabase demo URI belongs only in `DATABASE_URL`. [Supabase SSL and password encoding](https://supabase.com/docs/guides/database/connecting-to-postgres)

The resulting shape is:

```dotenv
DATABASE_URL=postgresql://postgres.PROJECT_REF:ENCODED_PASSWORD@YOUR_POOLER_HOST:5432/postgres?sslmode=require
FRONTEND_URL=http://localhost:5173
```

For a special-character password, these PowerShell lines encode it locally. Copy the output into the URI and clear your clipboard when finished.

```powershell
$traceguardPassword = Read-Host 'Supabase database password' -AsSecureString
[Uri]::EscapeDataString([System.Net.NetworkCredential]::new('', $traceguardPassword).Password)
Remove-Variable traceguardPassword
```

## 3. Create tables and your first TraceGuard account

Check `python --version` in a new PowerShell window. Use a native Windows Python 3.12 installation. A standard installer is available from [Python for Windows](https://www.python.org/downloads/windows/). Run these commands one at a time and continue after each succeeds:

```powershell
Set-Location E:\UNI\TraceGuard\backend
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m app.db.migrate
.\.venv\Scripts\python.exe -m app.services.access
.\.venv\Scripts\python.exe -m uvicorn app.main:create_app --factory
```

The migration command creates the TraceGuard tables and illustrative readiness catalogue in the selected database. The bootstrap command asks for **Organization name**, **Admin username**, and **Admin password**. For example, use `TraceGuard Demo` and `demo-admin`, with a unique password of 12–128 characters. These are the username and password you will use on the TraceGuard sign-in page. Run bootstrap once per new demo organization. Leave the API terminal open.

## 4. Start the frontend and sign in

In a second PowerShell window:

```powershell
Set-Location E:\UNI\TraceGuard\frontend
npm.cmd ci
npm.cmd run dev -- --strictPort
```

1. Open [API health](http://127.0.0.1:8000/health) and check for `{"status":"ok"}`.
2. Open [TraceGuard](http://localhost:5173). Sign in with your new TraceGuard username and password. **User accounts** should open.
3. Use **Create account** to make separate Quality, Warehouse, Compliance and Auditor logins. Start with Quality to create a test product, a trading party, and locations. Then sign in as Warehouse to create a batch and record custody. The new Supabase database begins without demo transactions.
4. If migrations report a timeout, check that the URI came from **Session pooler** and uses port `5432`. If they report password authentication failure, check the database password and its URL encoding. If the browser cannot reach the API, verify that health succeeds and the browser is open at the exact origin configured in `FRONTEND_URL`.

## Later deployment

Once you are ready to publish, push the Git repository, deploy FastAPI to Render and React to Vercel, and keep PostgreSQL in Supabase. Put the Supabase URI in Render's backend `DATABASE_URL`. Put only the public Render HTTPS API URL in Vercel's `VITE_API_BASE_URL` and set Render's `FRONTEND_URL` to the Vercel HTTPS origin. If you reuse the same Supabase project, your existing TraceGuard accounts and data carry over. Finish hosted health, HTTPS/CORS, sign-in and recovery verification at that point.
