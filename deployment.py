"""Validate Vercel settings without printing their values or contacting providers."""

import os
from pathlib import Path
from fastapi.responses import FileResponse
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
    password = env.get(DEMO_KEY, "")
    if len(password) < 24 or password.strip() != password:
        errors.append(DEMO_KEY)
    return errors


if __name__ == "__main__":
    issues = problems(os.environ)
    if issues:
        raise SystemExit(
            "Missing or invalid deployment settings/assets: " + ", ".join(issues)
        )
    print("Configuration and assets checked.")
