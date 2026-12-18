# Private Vercel deployment

Deploy the branch containing this FastAPI version from the repository root. Keep staging private and use synthetic contacts. This configuration does not create accounts, publish code or connect real messaging channels.

## Temporary SQLite demo

1. In a demo project select FastAPI and the repository root. Use the build command from vercel.json. Check that the production branch contains this version.
2. Generate a unique reviewer password with `python -c "import secrets; print(secrets.token_urlsafe(24))"`. Save it privately. Set **PILOT_SQLITE_DEMO_PASSWORD** as a sensitive Production variable before deploying. It must be at least 24 characters with no surrounding whitespace. No other variable is required.
3. Deploy the new commit. Sign in as `reviewer@example.com` with that password. Check the SQLite banner and try a synthetic lead. Share access privately. Sessions last 30 minutes.
4. In demo mode the database, Supabase credentials, model settings and scheduled actions are ignored. Use the simulator to advance time. Everyone using the same instance shares its sample leads. Switching instances, cold starts and new deployments can reset the view. Use synthetic inputs only.
5. To restore persistent mode, remove the demo variable, configure the settings below and redeploy. No demo records are copied to PostgreSQL.

## 1. Prepare Supabase

1. Create a dedicated project in an available India region. In SQL Editor run [001_postgres.sql](../001_postgres.sql) using the project owner. It creates five tables, enables row-level security and revokes direct access from browser roles. Use an empty project to avoid name conflicts. The backend must connect as the table owner or a dedicated server role with appropriate policies.
2. Disable public sign-ups. Create a confirmed staff user in Authentication. Copy the user's UUID, project URL and publishable key. The backend checks the UUID against an allowlist on login and on every authenticated request. All allowed users share one workspace and have the same privileges.
3. Copy the transaction pooler connection string from Connect. Use the SQLAlchemy prefix `postgresql+psycopg://`, URL-encode the password and enable TLS with `sslmode=require`. Preserve the supplied host, username, database and pooler port. The engine disables prepared statements and local pooling for this connection. See [Supabase pooler guidance](https://supabase.com/kb/troubleshooting/disabling-prepared-statements-qL8lEL).
4. Keep database credentials exclusively in the server environment. Never add a service-role key to the web application. For a restricted preview, use a separate Supabase project and separate staff accounts.

## 2. Configure Vercel

After the candidate publishes this branch, import the GitHub repo. Use Node.js 24.x and Python 3.13. Select the FastAPI preset and repository root, set the production branch to vercel-deployment and leave build, installation and output overrides unset. vercel.json builds the React dashboard into static/ with esbuild. Ensure Vercel system environment variables are available. Set these variables in the correct deployment environment before building. Keep all credentials in server-side environment variables.

| Variable | Value |
|---|---|
| DATABASE_URL | Supabase transaction pooler URL prepared above |
| SUPABASE_URL | HTTPS project URL without /auth/v1 |
| SUPABASE_PUBLISHABLE_KEY | Project publishable key |
| PILOT_STAFF_IDS | Comma-separated approved Auth user UUIDs |
| CRON_SECRET | Independent random secret of at least 32 characters |
| PILOT_PROMPT | offline for the initial verification |
| OPENAI_API_KEY, OPENAI_MODEL | Only for explicitly approved paid inference with v1 or v2 |

For previews, configure a separate random CRON_SECRET even if no scheduled run is expected. The API checks its presence in every hosted environment. Copy each variable into Vercel individually. Avoid literal quotes, trailing spaces and line breaks. Redeploy after changing variables.

Generate the scheduler secret privately with a password manager. Never configure the local demo password, API token or DEMO on Vercel. Restrict access through deployment protection and apply rate limits to /api/pilot. Ensure the scheduler can reach the protected deployment.

[vercel.json](../vercel.json) requests the [Mumbai function region](https://vercel.com/docs/regions) and schedules a daily run for 04:00 UTC (09:30 IST). [Hobby scheduling](https://vercel.com/docs/cron-jobs/usage-and-pricing) can vary within that hour. This setting controls the function location only. It makes no guarantee about data residency across providers. The function [main.py](../main.py) serves FastAPI. Request paths are supplied as the route query parameter. The scheduled GET without a route requires the CRON_SECRET bearer token. Jobs check for expired clarifications and pending delivery. A lead that crosses the 24-hour deadline just after a run can wait nearly another day. Increase frequency on a suitable plan if needed. Avoid overlapping long-running jobs.

## 3. Check the release

1. In a private shell with deployment variables already exported, run `python deployment.py` using the project's Python environment. This checks the format of the settings and verifies that the reports and prompt files exist. It prints only missing or invalid names. It does not read .env automatically or verify account access.
2. After publishing the branch, check the Deployment checks workflow in GitHub Actions. Its PostgreSQL test uses two independent application engines competing for one slot. The workflow does not publish code, configure accounts or block Vercel automatically.
3. Check Vercel build logs for the FastAPI function and the generated dashboard.js and dashboard.css assets. Inspect the function logs after the first request. Avoid printing connection strings or user data.
4. Request `/api/pilot?route=/workspace` without signing in from a browser that can pass any platform-level protection. The expected application response is HTTP 401. HTTP 503 with ?Deployment configuration incomplete? means the function rejected settings or missing assets. Check the names in the function log. If the UI loads but the API returns 404, check the project root, active branch and main.py. If authentication succeeds but loading leads fails, verify pooler credentials, TLS and the five database tables.

## 4. Verify before sharing

- Confirm the build discovers the FastAPI function and its bundled React dashboard. Check that /api/pilot?route=/workspace rejects an unsigned request. Test a denied account and the allowlisted account. The browser receives an HTTP-only secure session cookie for up to 30 minutes. Sign out on shared devices.
- Use the [walkthrough](demo.md). Refresh after booking and redeploy to verify persistence. Submit two competing selections and confirm only one simulated reservation per slot. Verify that the browser cannot read the tables directly using the publishable key.
- Check the scheduler run and verify overdue leads reach review only once. Validate a backup restore in a separate project and rehearse rollback before connecting real customers. Retain the prior working deployment until the checks pass.
- For optional hosted AI, set PILOT_PROMPT=v1, a supported OpenAI model and its key, redeploy and verify the model in the sidebar. Check provider costs and response times. No paid calls were made during local verification.

The API currently accepts authenticated simulator traffic only. Live Instagram, website ingestion and calendar writes require verified webhook ingress, ownership checks, provider reconciliation, consent controls, audit retention and monitoring. Google Calendar opens a draft for manual saving. A single database write lock, full-workspace reads and a daily job suit a small demo. Load-test before expanding access.
