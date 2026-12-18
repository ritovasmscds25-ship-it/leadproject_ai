"""Validate Vercel settings without printing their values or contacting providers."""

import os
from pathlib import Path
from urllib.parse import urlsplit
from uuid import UUID

from fastapi.responses import FileResponse
from sqlalchemy.engine import make_url
from sqlalchemy.exc import ArgumentError

ROOT = Path(__file__).resolve().parent
ASSETS = (
    "results/results.json",
    "local/results.json",
    "prompts/scope.txt",
    "prompts/v1.txt",
    "prompts/v2.txt",
)


def dashboard_asset(request):
    # Match exact public URLs before API authorization. Never accept arbitrary paths.
    if request.method in ("GET", "HEAD") and request.url.path in (
        "/", "/dashboard.js", "/dashboard.css"
    ):
        name = request.url.path[1:] or "index.html"
        return FileResponse(ROOT / "static" / name)
    return None


DEMO_KEY = "PILOT_SQLITE_DEMO_PASSWORD"


def problems(env):
    errors = [file for file in ASSETS if not (ROOT / file).is_file()]
    if DEMO_KEY in env:
        password = env[DEMO_KEY]
        if len(password) < 24 or password.strip() != password:
            errors.append(DEMO_KEY)
        return errors
    try:
        db = make_url(env.get("DATABASE_URL", ""))
        if (
            db.drivername != "postgresql+psycopg"
            or not all((db.host, db.database, db.username, db.password))
            or db.query.get("sslmode") not in ("require", "verify-ca", "verify-full")
        ):
            errors.append("DATABASE_URL")
    except (ArgumentError, ValueError):
        errors.append("DATABASE_URL")
    try:
        url = urlsplit(env.get("SUPABASE_URL", ""))
        if (
            url.scheme != "https"
            or not url.hostname
            or url.username
            or url.password
            or url.path not in ("", "/")
            or url.query
            or url.fragment
        ):
            errors.append("SUPABASE_URL")
    except ValueError:
        errors.append("SUPABASE_URL")
    key = env.get("SUPABASE_PUBLISHABLE_KEY", "")
    if not key.strip() or key.startswith("sb_secret_"):
        errors.append("SUPABASE_PUBLISHABLE_KEY")
    try:
        for value in env.get("PILOT_STAFF_IDS", "").split(","):
            UUID(value.strip())
    except ValueError:
        errors.append("PILOT_STAFF_IDS")
    secret = env.get("CRON_SECRET", "")
    if (
        len(secret.strip()) < 32
        or not secret.isascii()
        or any(c.isspace() for c in secret)
    ):
        errors.append("CRON_SECRET")
    mode = env.get("PILOT_PROMPT", "offline")
    if mode not in ("offline", "v1", "v2"):
        errors.append("PILOT_PROMPT")
    if mode in ("v1", "v2"):
        if not env.get("OPENAI_API_KEY", "").strip():
            errors.append("OPENAI_API_KEY")
        if not env.get("OPENAI_MODEL", "gpt-4o-mini").strip():
            errors.append("OPENAI_MODEL")
    return errors


if __name__ == "__main__":
    issues = problems(os.environ)
    if issues:
        raise SystemExit(
            "Missing or invalid deployment settings/assets: " + ", ".join(issues)
        )
    print("Configuration and assets checked. Provider connections were not tested.")
