import os, asyncio, secrets
from fastapi.exceptions import RequestValidationError
from contextlib import asynccontextmanager
from typing import Literal
from fastapi import FastAPI, HTTPException
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field
from sqlalchemy.exc import SQLAlchemyError
from qualification import Website, Instagram, Reply, Provider
from workflow import Engine

engine = Engine(
    os.getenv("DATABASE_URL", "sqlite:///pilot.db"),
    Provider(os.getenv("PILOT_PROMPT", "offline")),
)
demo = os.getenv("DEMO", "0") == "1"


@asynccontextmanager
async def lifespan(app):
    async def worker():
        while True:
            await asyncio.sleep(10)
            try:
                await asyncio.to_thread(engine.tick)
            except (SQLAlchemyError, TimeoutError):
                continue

    job = asyncio.create_task(worker())
    yield
    job.cancel()


app = FastAPI(title="LeadPilot AI", lifespan=lifespan)


@app.middleware("http")
async def authorize(request, call_next):
    token = os.getenv("PILOT_API_TOKEN", "")
    if len(token.strip()) < 32:
        return JSONResponse({"detail": "Service not configured"}, 503)
    if not secrets.compare_digest(request.headers.get("authorization", "").encode(), ("Bearer " + token).encode()):
        if request.url.path == "/health":
            return JSONResponse({"ok": True})
        return JSONResponse({"detail": "Authentication required"}, 401)
    return await call_next(request)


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
    return {l["id"]: l for l in engine.all()}[lid]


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


@app.post("/demo/fault/{stage}")
def fault(stage: Literal["delivery", "crm", "calendar_ack"]):
    if not demo:
        raise HTTPException(403)
    engine.faults[stage] = 3 if stage == "delivery" else 1
    return health()
