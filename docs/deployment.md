# Private demonstration setup

Use synthetic leads. Stop the local launcher before using port 8501. Keep the deployment on a trusted machine. The dashboard uses one shared password and checks a 30-minute session on each interaction. Sign out when done. All signed-in users have the same access.

1. Generate two independent random values with a password manager. Use at least 32 URL-safe characters for PILOT_API_TOKEN and at least 16 for PILOT_STAFF_PASSWORD. Never put either in browser code, source control or screenshots.
2. For Compose, create a private .env beside compose.yaml with just these two variables, one NAME=value per line. Run `docker compose config --quiet`, then `docker compose up --build -d`. Keep the token on the server. The API stays internal. The dashboard binds to 127.0.0.1 on port 8501. A named volume stores SQLite. Use one API process.
3. For manual startup, install dependencies as in README. Export the same API token to both terminals and the staff password only to Streamlit. Leave PILOT_LOCAL_DEMO unset, DEMO=0 and PILOT_PROMPT=offline. Start the two commands in README. Manual startup reads the shell environment directly.
4. Visit http://127.0.0.1:8501 and verify that a wrong password blocks access. Sign in, submit a synthetic lead, test opt-out, check CRM and sign out. Verify the lead persists after restart. Use `docker compose down` to stop while preserving the volume.

The API requires Authorization with a Bearer token for data, documentation and writes. Without a token only /health returns a minimal readiness flag. Missing server configuration returns 503. The webhook routes accept internal simulator data. Keep them private. For remote evaluation use a private tunnel or a restricted TLS gateway with rate limiting.

## Remaining deployment checks

Docker image build, volume permissions, restart recovery on the target host and backup restoration require a Docker host. Configure individual staff identities, role checks, audit retention, monitoring, rate limits and a tested rollback before accepting customer data. Verify channel identity, webhook signatures and consent at a separate ingress. Integrate real delivery and calendar availability with reconciliation before enabling bookings. The Google Calendar link opens a draft only. No public service or live accounts are provisioned by this configuration.
