# FastAPI deployment

## Temporary SQLite demo

1. Use the repository and production branch connected to the review URL. Select FastAPI, Python 3.13, Node 24 and the repository root. Leave output and install overrides empty. The build command in vercel.json bundles the React dashboard.
2. Run `python -c "import secrets; print(secrets.token_urlsafe(24))"` privately. Save the password in a password manager. Add it to Vercel as **PILOT_SQLITE_DEMO_PASSWORD** for Production and mark it sensitive. It must be at least 24 characters with no surrounding whitespace. Use a separate value if enabling Preview.
3. Publish the SQLite version and confirm the build uses main.py. Open the production link in a private browser window. Sign in with `reviewer@example.com` and the password. Try a synthetic lead, book a slot, then sign out. Share the password privately. Sessions last 30 minutes.
4. If the homepage loads but the API returns 503, check the deployment logs for missing settings or assets. Password changes require a new deployment. An unsigned request to /api/pilot?route=/workspace should receive HTTP 401 after setup.

SQLAlchemy creates the tables automatically in /tmp/leadproject-review.db on Vercel. Each instance has its own temporary file. Cold starts, scaling and redeployment can reset or change the records visible to a reviewer. All reviewers on an instance share sample leads. Use the simulator to advance time. No external database, scheduled tasks, model keys or SQL setup are required.

For a persistent local demo follow the README. The local file is vercel-demo.db. No existing remote data is imported or deleted.
