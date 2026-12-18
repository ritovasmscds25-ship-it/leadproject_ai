"""Shared ASGI service for Vercel and local development."""

import hashlib
import hmac
import json
import time
from pathlib import Path
import os
import secrets

import httpx
from fastapi import FastAPI, HTTPException
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field, SecretStr
from sqlalchemy.exc import SQLAlchemyError
from typing import Literal

from deployment import DEMO_KEY, dashboard_asset, problems
from qualification import Website, Instagram, Reply, Provider
from workflow import Engine

sqlite_demo = DEMO_KEY in os.environ
if sqlite_demo and problems(os.environ):
    raise RuntimeError("Incomplete SQLite demo configuration")
hosted = bool(sqlite_demo or os.getenv("VERCEL") or os.getenv("SUPABASE_URL"))
database = "sqlite://" if sqlite_demo else os.getenv("DATABASE_URL", "")
if hosted and not sqlite_demo and not database.startswith("postgresql+psycopg://"):
    raise RuntimeError("Configure a PostgreSQL connection for Vercel")
engine = Engine(
    database or "sqlite:///vercel-demo.db",
    Provider("offline" if sqlite_demo else os.getenv("PILOT_PROMPT", "offline")),
)
demo = sqlite_demo or (not hosted and os.getenv("DEMO") == "1")
app = FastAPI(docs_url=None, redoc_url=None, openapi_url=None)
session_name = "pilot_demo_session" if sqlite_demo else "pilot_session"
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


class AuthUnavailable(Exception):
    pass


async def supabase(path, **kwargs):
    url = os.getenv("SUPABASE_URL", "").rstrip("/")
    key = os.getenv("SUPABASE_PUBLISHABLE_KEY")
    if not url.startswith("https://") or not key:
        raise AuthUnavailable()
    headers = {"apikey": key, **kwargs.pop("headers", {})}
    try:
        async with httpx.AsyncClient(timeout=8, trust_env=False) as client:
            result = await client.request(
                "POST" if "json" in kwargs else "GET",
                url + "/auth/v1/" + path,
                headers=headers,
                **kwargs,
            )
            if result.status_code in (400, 401, 403, 422):
                return {}
            result.raise_for_status()
            data = result.json()
            if not isinstance(data, dict):
                raise AuthUnavailable()
            return data
    except (httpx.HTTPError, ValueError):
        raise AuthUnavailable() from None


def staff(user):
    allowed = {v.strip().lower() for v in os.getenv("PILOT_STAFF_IDS", "").split(",")}
    return bool(user.get("id") and user["id"].lower() in allowed)


async def authorized(request):
    token = request.cookies.get(session_name, "")
    if sqlite_demo:
        return valid_demo_session(token)
    if not hosted:
        key = os.getenv("PILOT_API_TOKEN", "")
        return matches(token, local_session) or (
            len(key) >= 32
            and matches(request.headers.get("authorization", ""), "Bearer " + key)
        )
    if not token or not token.isascii() or not token.isprintable():
        return False
    return staff(await supabase("user", headers={"Authorization": "Bearer " + token}))


@app.middleware("http")
async def authorize(request, call_next):
    try:
        response = dashboard_asset(request) or await dispatch(request, call_next)
    except AuthUnavailable:
        response = JSONResponse({"detail": "Authentication service unavailable"}, 503)
    response.headers["Cache-Control"] = "private, no-store"
    return response


@app.exception_handler(AuthUnavailable)
async def auth_failed(request, exc):
    return JSONResponse({"detail": "Authentication service unavailable"}, 503)


async def dispatch(request, call_next):
    # One Vercel Python function. Dispatch only to the FastAPI router.
    path = request.url.path
    if path == "/api/pilot":
        path = request.query_params.get("route", "/cron")
        if not path.startswith("/") or "//" in path:
            return JSONResponse({"detail": "Unknown route"}, 404)
        request.scope["path"] = path
    if path == "/cron":
        if sqlite_demo:
            return JSONResponse({"scheduled": False})
        secret = os.getenv("CRON_SECRET", "")
        if len(secret) < 32 or not matches(
            request.headers.get("authorization", ""), "Bearer " + secret
        ):
            return JSONResponse({"detail": "Invalid scheduler credentials"}, 401)
    elif (
        request.method != "GET"
        and (hosted or not request.headers.get("authorization"))
        and request.headers.get("x-pilot") != "dashboard"
    ):
        return JSONResponse({"detail": "Invalid request"}, 403)
    elif path not in ("/login", "/logout") and not await authorized(request):
        return JSONResponse({"detail": "Sign in required"}, 401)
    return await call_next(request)


class Login(BaseModel):
    email: str = Field(default="", max_length=254)
    password: SecretStr = Field(max_length=512)


@app.post("/login")
async def login(body: Login):
    password = body.password.get_secret_value()
    if sqlite_demo:
        if body.email.strip().lower() != "reviewer@example.com" or not matches(
            password, os.environ[DEMO_KEY]
        ):
            raise HTTPException(401, "Invalid staff credentials")
        payload = f"{int(time.time()) + 1800}.{secrets.token_hex(16)}"
        token = f"{payload}.{demo_signature(payload)}"
    elif hosted:
        result = await supabase(
            "token?grant_type=password",
            json={"email": body.email, "password": password},
        )
        token = result.get("access_token") if staff(result.get("user") or {}) else None
    else:
        expected = os.getenv("PILOT_STAFF_PASSWORD", "")
        token = (
            local_session
            if len(expected.strip()) >= 16 and matches(password, expected)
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


@app.get("/cron")
def cron():
    engine.tick()
    return {"ok": True}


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
        temporary=sqlite_demo,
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
