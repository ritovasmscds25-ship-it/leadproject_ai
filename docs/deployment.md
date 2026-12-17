# Private Vercel deployment

Deploy the **vercel-deployment** branch from the repository root. The main branch still contains the Streamlit version. Keep staging private and use synthetic contacts. This configuration does not create accounts, publish code or connect real messaging channels.

## 1. Prepare Supabase

1. Create a dedicated project in an available India region. In SQL Editor run [001_postgres.sql](../001_postgres.sql) using the project owner. It creates five tables, enables row-level security and revokes direct access from browser roles. Use an empty project to avoid name conflicts. The backend must connect as the table owner or a dedicated server role with appropriate policies.
2. Disable public sign-ups. Create a confirmed staff user in Authentication. Copy the user's UUID, project URL and publishable key. The backend checks the UUID against an allowlist on login and on every authenticated request. All allowed users share one workspace and have the same privileges.
3. Copy the transaction pooler connection string from Connect. Use the SQLAlchemy prefix `postgresql+psycopg://`, URL-encode the password and enable TLS with `sslmode=require`. Preserve the supplied host, username, database and pooler port. The engine disables prepared statements and local pooling for this connection. See [Supabase pooler guidance](https://supabase.com/kb/troubleshooting/disabling-prepared-statements-qL8lEL).
4. Keep database credentials exclusively in the server environment. Never add a service-role key to the web application. For a restricted preview, use a separate Supabase project and separate staff accounts.

## 2. Configure Vercel

After the candidate publishes this branch, import the GitHub repo. Select the Next.js preset and repository root, set the production branch to vercel-deployment and use npm ci and npm run build. Ensure Vercel system environment variables are available. Set these variables in the correct deployment environment before building. Do not use NEXT_PUBLIC_ prefixes.

| Variable | Value |
|---|---|
| DATABASE_URL | Supabase transaction pooler URL prepared above |
| SUPABASE_URL | HTTPS project URL without /auth/v1 |
| SUPABASE_PUBLISHABLE_KEY | Project publishable key |
| PILOT_STAFF_IDS | Comma-separated approved Auth user UUIDs |
| CRON_SECRET | Independent random secret of at least 32 characters |
| PILOT_PROMPT | offline for the initial verification |
| OPENAI_API_KEY, OPENAI_MODEL | Only for explicitly approved paid inference with v1 or v2 |

Generate the scheduler secret privately with a password manager. Never configure the local demo password, API token or DEMO on Vercel. Restrict access through deployment protection and apply rate limits to /api/pilot. Ensure the scheduler can reach the protected deployment.

[vercel.json](../vercel.json) requests the [Mumbai function region](https://vercel.com/docs/regions) and schedules a daily run at 04:00 UTC (09:30 IST). This setting controls the function location only. It makes no guarantee about data residency across providers. The function [api/pilot.py](../api/pilot.py) serves FastAPI. Request paths are supplied as the route query parameter. The scheduled GET without a route requires the CRON_SECRET bearer token. Jobs check for expired clarifications and pending delivery. A lead that crosses the 24-hour deadline just after a run can wait nearly another day. Increase frequency on a suitable plan if needed. Avoid overlapping long-running jobs.

## 3. Verify before sharing

- Confirm the build discovers the Python function and Next.js page. Check that /api/pilot?route=/workspace rejects an unsigned request. Test a denied account and the allowlisted account. The browser receives an HTTP-only secure session cookie for up to 30 minutes. Sign out on shared devices.
- Use the [walkthrough](demo.md). Refresh after booking and redeploy to verify persistence. Submit two competing selections and confirm only one simulated reservation per slot. Verify that the browser cannot read the tables directly using the publishable key.
- Check the scheduler run and verify overdue leads reach review only once. Validate a backup restore in a separate project and rehearse rollback before connecting real customers. Retain the prior working deployment until the checks pass.
- For optional hosted AI, set PILOT_PROMPT=v1, a supported OpenAI model and its key, redeploy and verify the model in the sidebar. Check provider costs and response times. No paid calls were made during local verification.

The API currently accepts authenticated simulator traffic only. Live Instagram, website ingestion and calendar writes require verified webhook ingress, ownership checks, provider reconciliation, consent controls, audit retention and monitoring. Google Calendar opens a draft for manual saving. A single database write lock, full-workspace reads and a daily job suit a small demo. Load-test before expanding access.
