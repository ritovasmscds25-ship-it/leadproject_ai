"""Shared ASGI service for Vercel and local development."""

import hashlib
import hmac
import json
import time
from pathlib import Path
import os
import secrets

from tempfile import gettempdir
from fastapi import FastAPI, HTTPException
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field, SecretStr
from sqlalchemy.exc import SQLAlchemyError
from typing import Literal

from deployment import DEMO_KEY, dashboard_asset, problems
from qualification import Website, Instagram, Reply, Provider
from workflow import Engine

hosted = bool(os.getenv("VERCEL") or DEMO_KEY in os.environ)
if hosted and problems(os.environ):
    raise RuntimeError("Incomplete SQLite demo configuration")
database = Path(gettempdir()) / "leadproject-review.db" if hosted else Path("vercel-demo.db")
engine = Engine(
    "sqlite:///" + database.as_posix(),
    Provider("offline" if hosted else os.getenv("PILOT_PROMPT", "offline")),
)
demo = hosted or os.getenv("DEMO") == "1"
app = FastAPI(docs_url=None, redoc_url=None, openapi_url=None)
session_name = "pilot_demo_session" if hosted else "pilot_session"
local_session = secrets.token_urlsafe(32)


def matches(actual, expected):
    return secrets.compare_digest(actual.encode(), expected.encode())


def demo_signature(payload):
    # Stateless login survives a cold start even though demo leads do not.
    return hmac.new(
        os.environ[DEMO_KEY].encode(), b"reviewer:" + payload.encode(), hashlib.sha256
    ).hexdigest()


def valid_demo_session(token):
    payload, _, signature = token.rpartition(".")
    expiry, _, nonce = payload.partition(".")
    return (
        len(expiry) == 10 and expiry.isascii() and expiry.isdigit()
        and int(expiry) > time.time() and len(nonce) == 32
        and matches(signature, demo_signature(payload))
    )


def authorized(request):
    token = request.cookies.get(session_name, "")
    if hosted:
        return valid_demo_session(token)
    key = os.getenv("PILOT_API_TOKEN", "")
    return matches(token, local_session) or (
        len(key) >= 32
        and matches(request.headers.get("authorization", ""), "Bearer " + key)
    )


@app.middleware("http")
async def authorize(request, call_next):
    response = dashboard_asset(request) or await dispatch(request, call_next)
    response.headers["Cache-Control"] = "private, no-store"
    return response


async def dispatch(request, call_next):
    # One Vercel Python function. Dispatch only to the FastAPI router.
    path = request.url.path
    if path == "/api/pilot":
        path = request.query_params.get("route", "")
        if not path.startswith("/") or "//" in path:
            return JSONResponse({"detail": "Unknown route"}, 404)
        request.scope["path"] = path
    if (
        request.method != "GET"
        and (hosted or not request.headers.get("authorization"))
        and request.headers.get("x-pilot") != "dashboard"
    ):
        return JSONResponse({"detail": "Invalid request"}, 403)
    elif path not in ("/login", "/logout") and not authorized(request):
        return JSONResponse({"detail": "Sign in required"}, 401)
    return await call_next(request)


class Login(BaseModel):
    email: str = Field(default="", max_length=254)
    password: SecretStr = Field(max_length=512)


@app.post("/login")
async def login(body: Login):
    password = body.password.get_secret_value()
    if hosted:
        if body.email.strip().lower() != "reviewer@example.com" or not matches(
            password, os.environ[DEMO_KEY]
        ):
            raise HTTPException(401, "Invalid staff credentials")
        payload = f"{int(time.time()) + 1800}.{secrets.token_hex(16)}"
        token = f"{payload}.{demo_signature(payload)}"
    else:
        expected = os.getenv("PILOT_STAFF_PASSWORD", "")
        if len(expected.strip()) < 16:
            return JSONResponse({"code": "local_setup"}, 503)
        token = (
            local_session
            if matches(password, expected)
            else None
        )
    if not token:
        raise HTTPException(401, "Invalid staff credentials")
    result = JSONResponse({"ok": True})
    result.set_cookie(
        session_name,
        token,
        httponly=True,
        secure=hosted,
        samesite="strict",
        max_age=1800,
    )
    return result


@app.post("/logout")
def logout():
    response = JSONResponse({"ok": True})
    response.delete_cookie(session_name)
    return response


@app.get("/evaluation")
def evaluation():
    return {
        name: variant["metrics"]["all"]
        for folder in ("results", "local")
        for name, variant in json.loads(
            (Path(__file__).parent / folder / "results.json").read_text(encoding="utf8")
        )["variants"].items()
    }


@app.get("/workspace")
def workspace():
    return {
        "health": health(),
        "leads": sorted(engine.all(), key=lambda x: x["updated"], reverse=True),
    }


@app.exception_handler(RequestValidationError)
async def invalid_input(request, exc):
    return JSONResponse({"detail": "Invalid request fields"}, 422)


@app.exception_handler(KeyError)
@app.exception_handler(ValueError)
@app.exception_handler(SQLAlchemyError)
@app.exception_handler(TimeoutError)
async def failure(request, e):
    return JSONResponse(
        {"detail": "Unavailable or invalid operation"},
        404 if isinstance(e, KeyError) else 409 if isinstance(e, ValueError) else 503,
    )


@app.get("/health")
def health():
    return dict(
        mode=engine.provider.variant,
        model=engine.provider.model,
        demo=demo,
        temporary=hosted,
        calendar="simulated",
        delivery="simulated",
    )


@app.post("/webhooks/website")
def web(p: Website):
    return engine.submit("website", p.model_dump())


@app.post("/webhooks/instagram")
def insta(p: Instagram):
    return engine.submit("instagram", p.model_dump())


@app.get("/leads")
def leads():
    return engine.all()


@app.get("/leads/{lid}")
def detail(lid: str):
    return engine.detail(lid)


@app.post("/leads/{lid}/reply")
def reply(lid: str, p: Reply):
    return engine.submit("reply", p.model_dump(), lid)


class Feedback(BaseModel):
    action: Literal["accept", "resolve", "retry"]
    label: Literal["Hot", "Warm", "Cold"] | None = None
    rationale: str = Field(min_length=1, max_length=500)


@app.post("/reviews/{rid}/resolve")
def resolve(rid: str, p: Feedback):
    if p.action == "retry" and not demo:
        raise HTTPException(403)
    result = engine.resolve(rid, p.model_dump())
    engine.flush()
    return result


@app.get("/operations")
def ops():
    return engine.ops()


@app.post("/demo/advance")
def advance():
    if not demo:
        raise HTTPException(403)
    engine.tick(24)
    return health()
