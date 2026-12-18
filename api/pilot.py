"""Vercel-only entry point. Never fall back to local SQLite or password login."""

import logging
import os

from fastapi import FastAPI
from fastapi.responses import JSONResponse

from deployment import problems

issues = problems(os.environ)


def create_app():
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

        return app

    from server import app

    return app


# Vercel discovers the ASGI application through a module-level assignment.
app = create_app()
