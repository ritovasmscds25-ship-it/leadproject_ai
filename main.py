"""Vercel-only entry point. Require explicit configuration for the temporary SQLite demo."""

import logging
import os

from fastapi import FastAPI
from fastapi.responses import JSONResponse

from deployment import DEMO_KEY, dashboard_asset, problems

issues = problems(os.environ)


def create_app():
    if issues:
        logging.error("Check deployment settings or assets: %s", ", ".join(issues))
        app = FastAPI(openapi_url=None)

        @app.middleware("http")
        async def unavailable(request, call_next):
            return dashboard_asset(request) or JSONResponse(
                {
                    "detail": "Deployment configuration incomplete",
                    "code": "reviewer_setup" if issues == [DEMO_KEY] else "missing_assets",
                },
                503,
                headers={"Cache-Control": "no-store"},
            )

        return app

    from pilot_service import app

    return app


# Vercel discovers the ASGI application through a module-level assignment.
app = create_app()
