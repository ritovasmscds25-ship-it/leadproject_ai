# leadproject_ai · Vercel edition

This branch runs the sales workspace in Next.js and FastAPI. The original Streamlit, SQLite and Docker walkthrough remains on `main`. Use synthetic data only. The simulator accepts website forms and Instagram-style messages. It never sends real messages, reserves live calendar slots or creates meeting invitations.

[Deploy on Vercel](docs/deployment.md) · [Demo](docs/demo.md) · [Workflow](specs/ARCHITECTURE.md) · [Scoring](specs/SCORING_RUBRIC.md) · [Prompts](prompts/README.md) · [Evaluation](docs/analysis.md) · [Checklist](specs/ACCEPTANCE_CRITERIA.md)

## Windows PowerShell

Use Node.js 24.x with npm, Python 3.13 and a fresh environment. Run from the repository root.

~~~powershell
py -3.13 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
npm.cmd ci
$env:PILOT_STAFF_PASSWORD = [System.Net.NetworkCredential]::new('', (Read-Host 'Local staff password, at least 16 characters' -AsSecureString)).Password
$env:DEMO = '1'
.\.venv\Scripts\python.exe -m uvicorn server:app --host 127.0.0.1 --port 8010 --no-access-log
~~~

In another terminal in the same directory run `npm.cmd run dev`.

## Linux

~~~bash
python3.13 -m venv .venv
.venv/bin/python -m pip install -r requirements-dev.txt
npm ci
read -rsp "Local staff password, at least 16 characters: " PILOT_STAFF_PASSWORD
export PILOT_STAFF_PASSWORD DEMO=1
.venv/bin/python -m uvicorn server:app --host 127.0.0.1 --port 8010 --no-access-log
~~~

Use `npm run dev` in a second terminal. Visit http://127.0.0.1:3000 and enter a synthetic email and the password you chose. Local authentication checks the password only. Keep both processes on loopback. Leave SUPABASE_URL, DATABASE_URL and VERCEL unset for the offline demo. The local database is vercel-demo.db. On Linux use .venv/bin/python in place of the Windows path below.

## Design and migration

The original assignment specified Streamlit, Plotly and pandas. This branch uses React components and CSS charts for the requested Vercel migration. It drops the duplicate UI, container files, launcher, packaging script and unused Python dependencies. The original requirements and planning specifications describe the earlier design. Refer to this README and the deployment guide for this branch.

- FastAPI validates source identifiers, contact details and replies. A typed LangGraph runs consent, scope, evidence checks and deterministic scoring. A model can extract quoted facts only. Unsupported requests are parked, STOP cancels queued messages and sensitive requests go to staff. Explicit non-commercial intent can be Cold even when a short greeting still needs clarification.
- The service uses validated form fields first. INR amounts, service, deadline and authority inform the score. It asks for missing details once. Scores of 75 or above can lead to an invitation when safety and confidence allow. A numbered choice reserves a simulated 30-minute slot. The CRM stores UTC slot keys and displays India time.
- SQLAlchemy stores versioned lead history and outbox items together. Event hashes prevent replays. Normalized trusted contacts associate new events with known leads. A unique slot key and PostgreSQL transaction lock serialize writers across instances. This is a small demonstration. Model retries can keep other writers waiting, and the workspace loads all records.
- Python runs behind /api/pilot on Vercel. In development Next.js proxies that URL to port 8010. The hosted API uses Supabase Auth and PostgreSQL. A daily cron job replaces the local background loop. See [deployment](docs/deployment.md) for timing and limitations.
- The default extractor runs offline. For hosted inference set PILOT_PROMPT=v1 or v2 with OPENAI_API_KEY and OPENAI_MODEL. This uses the existing OpenAI adapter and can incur charges. Use synthetic messages only. Ollama remains available for local comparisons with qwen2.5:3b.

## Deployment checks

The Vercel entry point requires the server variables listed in [the setup guide](docs/deployment.md). Run `python deployment.py` with these variables exported in a private shell to check their format and the bundled data files. The command reads the current environment only. It never contacts providers. Local development uses server:app and skips cloud configuration.

The [Linux workflow](.github/workflows/deployment.yml) checks the schema in a temporary PostgreSQL 17 database, runs the Python suite, builds Next.js with Node 24 and runs Chrome tests. It contains no deployment step. Check its result separately from Vercel.

## Verification

~~~powershell
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe evaluate.py
npm.cmd run build
npm.cmd test
~~~

Browser tests need Microsoft Edge or BROWSER_CHANNEL=chrome and an installed Chrome browser. They start a production Next.js server on 3024 and an isolated in-memory API on 8024. Playwright routes API requests to that process. The tests leave the local demo database alone. Running next start alone does not launch Python.

[Offline results](results/report.md) and [local Qwen results](local/report.md) are saved regression measurements on 50 synthetic scenarios. The original held split was inspected during debugging. No independent accuracy claim follows. Run evaluate.py --local with Ollama running to repeat both Qwen variants. Paid comparisons require the explicit --live --approve-paid flags. Tests mock the paid provider. Never commit .env files, raw customer data or private assignment materials.

If the dashboard cannot connect, check both local processes and port 8010. If sign-in fails check the password length, staff UUID allowlist and environment mode. Use a separate database for previews and do not enable customer traffic.

## AI assistance

Codex helped build the original workflow, examples, documentation, tests, evaluation and demo assets, then migrated this branch to React and serverless Python, wrote the setup instructions and ran local checks. Previously generated PDFs and recordings describe the Streamlit version. The candidate controls publishing, accounts and submission.
