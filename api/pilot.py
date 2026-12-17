"""Vercel-only entry point. Never fall back to local SQLite or password login."""

import logging
import os

from fastapi import FastAPI
from fastapi.responses import JSONResponse

from deployment import problems

issues = problems(os.environ)
if issues:
    logging.error("Check deployment settings or assets: %s", ", ".join(issues))
    app = FastAPI(openapi_url=None)

    @app.middleware("http")
    async def unavailable(request, call_next):
        return JSONResponse(
            {"detail": "Deployment configuration incomplete"},
            503,
            headers={"Cache-Control": "no-store"},
        )
else:
    from server import app as app
