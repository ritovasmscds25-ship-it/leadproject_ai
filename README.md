# LeadPilot AI

Capture Instagram-style DMs and website forms, qualify a buyer, inspect the score and simulate a consultation or follow-up. Use synthetic data only. The default demo runs offline with SQLite. No API key is required.

**Already set up on Windows?** Run `.\.venv\Scripts\python.exe demo.py` from the project folder and open [Simulator in the dashboard](http://127.0.0.1:8501) using the sidebar.

## Private deployment

Use [the setup guide](docs/deployment.md) for Docker Compose or manual startup. The one-command launcher is for a trusted local computer only. It binds both services to loopback and shares a temporary API token between processes. Anyone able to open that local dashboard can operate it. Never forward the launcher ports.

## Run Qwen locally on Windows

Install [Ollama](https://ollama.com/download/windows) once, then run `ollama pull qwen2.5:3b` in a new PowerShell window. Skip both steps if the model already appears in `ollama list`. Start the Ollama desktop app and stop any previous demo with Ctrl+C. After Python setup below, run

~~~powershell
.\.venv\Scripts\python.exe demo.py --local
~~~

Wait for the dashboard, then check the sidebar for `qwen2.5:3b`. Open Simulator and try the four scenarios below. The first GPU warm-up may take several minutes. The local demo uses `qwen.db`, separate from the offline demo. Replays reuse the stored result. Stop the demo and rename that database to an unused backup name for a fresh recording.

To compare both prompts, run `.\.venv\Scripts\python.exe evaluate.py --local`. Avoid using the model for other work during timing measurements. Open Evaluation and select `local/results.json` or read `local/report.md`. The model runs on this computer at 127.0.0.1:11434. There is no external API fee. Electricity and hardware costs are unmeasured. Calendar and messaging remain simulated. No OpenAI credentials are needed.

## How one enquiry becomes a booking

1. **Capture**. [api.py](api.py) accepts a website form or an Instagram message. [workflow.py](workflow.py) checks for a repeated event, matches the contact and checks consent and safety.
2. **Qualify**. [qualification.py](qualification.py) extracts facts using offline rules, local Qwen or OpenAI. Missing details can trigger up to two questions in one message.
3. **Score**. For the first website example, a chatbot earns 25 points, INR 200,000 earns 20, delivery in 21 days earns 20, the owner earns 15, service fit earns 10 and email earns 5. That makes **95/100, Hot**.
4. **Act**. The `decide` function in [workflow.py](workflow.py) chooses the next step. The CRM saves the decision and pending message together. The `flush` method checks delivery rules before sending. The buyer picks a slot to confirm the simulated meeting.

A score describes buying interest. The status tells you what happens next. A complaint goes straight to a person even if the buyer would otherwise qualify as Hot.

## Run on Windows PowerShell

Use Python 3.13 and run from the project root. Skip installation when using the prepared virtual environment.

~~~powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe demo.py
~~~

## Run on Linux

~~~bash
python3.13 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python demo.py
~~~

Open [the dashboard](http://127.0.0.1:8501) and [interactive API](http://127.0.0.1:8000/docs). Ctrl+C stops the pair. The launcher defaults to offline rules. Pass --local for Qwen. Both modes use SQLite and demo controls. The native launcher keeps Ollama on the same host as the API and avoids a separate Docker setup. Linux and PostgreSQL have not been exercised here. Pins reflect the tested Windows Python 3.13 environment.

## Four scenarios to try

Select **Simulator**, choose a scenario and click **Capture lead**. Leave the advanced editor closed.

| Scenario | What to do next | Expected offline result |
|---|---|---|
| Website Hot | Enter `1` in Buyer reply and submit. Replay the original event. | One meeting, even after replay |
| Instagram Warm | Advance all leads 24h to simulate no reply | One follow-up after clarification |
| Student Cold | Inspect the conversation | Parked without outreach |
| Injection attempt | Open Review | A person takes over |

The sample IDs stay the same between runs. Reusing one shows the existing lead. See [the recording script](docs/demo.md) for the full walkthrough.

## Architecture and assumptions

[Workflow diagram](specs/ARCHITECTURE.md) · [Rubric](specs/SCORING_RUBRIC.md) · [Prompt pack](prompts/README.md) · [Product brief](docs/product.md) · [Checklist](specs/ACCEPTANCE_CRITERIA.md)

FastAPI and Pydantic validate two payloads. SQLAlchemy creates tables on startup. A typed LangGraph runs the consent and safety gate, extraction and decision in sequence. SQLite owns thread state between turns. The lead UUID identifies the thread. The model extracts facts only. Code controls transitions, scores, templates, suppression, provider keys and confirmations. Streamlit reads the API. Plotly shows actual CRM and evaluation data.

* A unique hash of channel, reply thread where relevant and source event ID protects replay. Reusing an ID with a changed body still replays. Phone digits, lowercased email and Instagram handles supplied in trusted simulator fields stand in for verified identifiers. Free-text contacts are unverified and cannot merge identities. Names alone never merge. Conflicting identifiers pause automation for review. Public use requires verified channel ownership.
* The database uses one JSON aggregate per lead for facts, history, outbox, meeting, reviews and errors. Separate identity, event and slot keys enforce uniqueness. This simplifies atomic writes and local restart recovery. The trade-off is full-record writes and limited reporting throughput. One API process serialises writes with a lock, including model calls. Do not add workers without row locks and transaction-safe outbox claims. SQLite starts via create_all. [Initial PostgreSQL DDL](001_postgres.sql) is generated by export_schema.py. For a separate PostgreSQL deployment install psycopg[binary] and set DATABASE_URL to a postgresql+psycopg connection string. Further schema changes need migrations.
* Safety and opt-out precede extraction. Manipulation gets review and a provisional score from prior evidence. Sensitive text never needs a model call. The local CRM stores synthetic conversation text and accepted quotes for reviewers. Operations exposes hashes, field names and error types. Never expose the internal API publicly or use real personal data. Rules and quote checks cannot catch every paraphrase or injection.
* The rubric gives 70 points to project clarity, budget and timing. Recognised services earn 25 need and 10 fit points. General software earns 15 and 5. Unsupported exploratory text earns zero until clarified. Foreign or unspecified currency gets the unknown budget weight. No exchange rate is assumed. A month is 30 days. Zero budget or explicit noncommercial intent caps at 39. Contact requires a trusted channel. The 75-point threshold and high need weight protect urgent buyers. Missing details can delay even a Hot invitation until a reply or timeout.
* Confidence follows the rubric with support 1 when any validated facts survive, 0 otherwise. Explicit noncommercial cues have a 0.70 floor so obvious spam can be parked. Below 0.65 after clarification goes to Mira. Confidence is heuristic. Ask once per stored lead, up to two questions in a single message. Reassess after 24 hours to allow a business day. Changes can reopen scoring. The cap of three simulated sends per rolling day allows a question, invitation and confirmation without repeated chasing. A worker checks due jobs every ten seconds. Demo time travel advances the whole database.
* Booking offers the next two open simulated slots at 3:30 PM and 5:30 PM India Standard Time, starting tomorrow in India. The screen, filters and messages use Asia/Kolkata. Storage keys and Google Calendar timestamps use UTC to preserve existing bookings. The calendar draft opens in India's time zone. A numbered selection grants permission. A unique slot prevents double booking. The 30-minute draft has no customer details. Saving it requires a signed-in user. This does not read live availability, create a Meet link or send invitations.
* Extraction, CRM and simulated delivery get up to three attempts with short 50/100 ms demo backoff. A CRM rollback can repeat extraction. If intake fails, retry the same webhook after HTTP 503. If storage itself is unavailable the upstream caller must retain that event. Operations shows failed intake keys and attempt history. Persistent extraction errors enter Review unless a schema-valid response allowed recovery of independently verified facts. See the prompt pack for fallback details. Inspect and resolve manually. Failed delivery can be retried from Review in demo mode only while current and unsuppressed. Pending sends survive restart. Real deployment needs durable provider reconciliation and rate-aware backoff.

## Evaluation

**Local Qwen results** · [Comparison](local/report.md) · [Case results](local/results.json) · [Why V1 was selected](docs/analysis.md#local-qwen-comparison)

Both Qwen prompts with rule support matched all 50 categories and routes in this regression run. V1 used fewer fallbacks and was faster. The original held split has been inspected during debugging, so collect new independent cases before estimating accuracy on new enquiries. Review simulated messages before considering any real delivery.

Run these checks separately when you want to verify the project or refresh the report.

~~~powershell
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe evaluate.py
~~~

On Linux use `.venv/bin/python` in both commands.


[Metrics](results/report.md) · [Case output](results/results.json) · [Failure analysis and reflection](docs/analysis.md)

Run `python evaluate.py` inside the environment to recreate results/results.json and results/report.md. The dashboard draws Plotly charts directly from saved JSON to avoid shipping duplicate JavaScript bundles. Run `python dataset.py` only to regenerate the authored cases.jsonl. The application never loads gold labels. Tests run the complete fixed-clock corpus twice. The saved report shows scenario durations excluding simulated waiting. Offline results measure the local workflow only.

### Paid comparison, only after explicit approval

Use the following in PowerShell from the project root after authorising paid use. The key is entered at a hidden prompt. The launcher never uses the paid adapter. Each variant processes 50 cases, with up to three calls per eligible extraction and a 650-token completion limit per request. Set a provider spending limit first. No hard dollar limit is enforced by this script.

~~~powershell
$env:OPENAI_MODEL = "gpt-4o-mini"
$env:OPENAI_API_KEY = [System.Net.NetworkCredential]::new("", (Read-Host "OpenAI key" -AsSecureString)).Password
try {
  .\.venv\Scripts\python.exe evaluate.py --live --approve-paid --out live
} finally {
  Remove-Item Env:OPENAI_API_KEY
}
~~~

For estimated cost, replace the command inside the try block **before running** with the following. Enter verified rates for your selected model in USD per million tokens. Do not run both commands, since that would repeat paid calls.

~~~powershell
$inputRate = Read-Host "Input USD per million"
$outputRate = Read-Host "Output USD per million"
$source = Read-Host "Pricing page URL"
$date = Read-Host "Rate date YYYY-MM-DD"
.\.venv\Scripts\python.exe evaluate.py --live --approve-paid --out live --prices $inputRate $outputRate --source $source --date $date
~~~

On Linux with an approved key already exported run `.venv/bin/python evaluate.py --live --approve-paid --out live`. Read live/report.md and live/results.json before choosing a prompt. Check failures, usage, safety, missed Hot IDs, precision and latency. Pricing and provider availability are unverified. Usage gaps produce unavailable cost. Both variants use the same model, temperature zero, no seed, and fresh databases. Live outputs may vary. The adapter uses OpenAI Chat Completions with strict JSON Schema. Its HTTP contract was tested with a stub. No paid request was made.

For manual service configuration see .env.example. Variables are read from the shell. Use `python -m uvicorn api:app --no-access-log` and `python -m streamlit run dashboard.py` in separate terminals. PILOT_PROMPT defaults to offline. Setting it to v1 or v2 enables billable extraction when a key is present. DEMO=0 disables fault injection, manual retry and time travel.

## Troubleshooting and disclosure

If a port is busy, stop the earlier demo before starting another. If a sample replays, edit its event ID and identity for a new person. For a clean demo, stop the servers and rename pilot.db to an unused backup name. Keep backups private. If the dashboard is empty, check /health and run the evaluation from the root. If a synced folder locks SQLite, use a local unsynced copy.

Codex generated the implementation, labelled synthetic cases, tests, documentation and demo script from the supplied assignment kit. It executed the offline evaluation and automated checks, corrected failures and documented model fallbacks. It also helped produce the local video and PDFs, then updated access controls and packaging. Earlier media describe the demo at recording time. The candidate should review the assumptions, rehearse the design and review the local comparison before making performance claims. Publication and submission remain with the candidate.
## Conversation scope

LeadPilot handles technology project qualification and consultation bookings only.
The workflow checks the original enquiry before extraction, including replies.
An unrelated request returns a fixed scope_notice visible in the Simulator and CRM.
New unrelated enquiries are parked. Existing scores and slot offers are preserved.
Opt-outs and human escalation take priority. See test_scope_before_extraction and
test_scope_preserves_booking_and_consent in test_pilot.py.

The text filter is heuristic and may misread mixed requests or unfamiliar wording.
The model can only supply validated facts. Customer messages use fixed templates.
The stored evaluations include the scope guard. Separate interruption and scope tests cover additional wording.

The sign is email is reviewer@example.com
The password is Thisprojectisonetobethebestthereis

