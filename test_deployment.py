import ast
import os
from pathlib import Path
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

import pytest
from fastapi.testclient import TestClient
import pilot_service as server
from deployment import problems
from workflow import Engine


def settings():
    return {
        "VERCEL": "1",
        "DATABASE_URL": "postgresql+psycopg://"
        + "demo:example@localhost/test?sslmode=require",
        "SUPABASE_URL": "https://example.supabase.co",
        "SUPABASE_PUBLISHABLE_KEY": "sb_publishable_example",
        "PILOT_STAFF_IDS": "00000000-0000-4000-8000-000000000001",
        "CRON_SECRET": "c" * 32,
        "PILOT_PROMPT": "offline",
    }


def test_sqlite_reviewer(tmp_path):
    key = "PILOT_SQLITE_DEMO_PASSWORD"
    assert key in problems({key: "short"})
    env = {**os.environ, **settings(), key: "x" * 32, "PILOT_PROMPT": "v2",
           "PYTHONPATH": str(Path(__file__).resolve().parent)}
    program = """
import os
from fastapi.testclient import TestClient
from main import app
import pilot_service as service
c = TestClient(app, base_url="https://example.test", headers={"X-Pilot": "dashboard"})
url = "/api/pilot?route="
assert c.get(url + "/workspace").status_code == 401
login = {"email":"reviewer@example.com", "password":"wrong"}
assert c.post(url + "/login", json=login).status_code == 401
login["password"] = os.environ["PILOT_SQLITE_DEMO_PASSWORD"]
r = c.post(url + "/login", json=login)
assert r.status_code == 200 and "Secure" in r.headers["set-cookie"]
token = c.cookies.get(service.session_name)
assert not service.valid_demo_session(token + "x")
assert service.engine.db.dialect.name == "sqlite"
data = c.get(url + "/workspace").json()
assert data["health"]["temporary"] and data["health"]["mode"] == "offline"
assert c.post(url + "/webhooks/instagram", json={
    "event_id":"demo1", "username":"buyer", "message":"Hi"}).status_code == 200
assert len(c.get(url + "/workspace").json()["leads"]) == 1
assert c.get("/api/pilot").json() == {"scheduled": False}
c.post(url + "/logout")
assert c.get(url + "/workspace").status_code == 401
"""
    subprocess.run([sys.executable, "-c", program], cwd=tmp_path, env=env, check=True)
    assert not list(tmp_path.glob("*.db"))


def test_settings():
    base = settings()
    assert not problems(base)
    for name, bad in {
        "DATABASE_URL": base["DATABASE_URL"].split("?")[0],
        "SUPABASE_URL": "http://example.com",
        "SUPABASE_PUBLISHABLE_KEY": "sb_secret_example",
        "PILOT_STAFF_IDS": "email@example.com",
        "CRON_SECRET": "short",
        "PILOT_PROMPT": "ollama-v1",
    }.items():
        assert problems({**base, name: bad}) == [name]
    assert problems({**base, "PILOT_PROMPT": "v1"}) == ["OPENAI_API_KEY"]


def test_vercel_can_discover_entrypoint():
    # A conditional export works at runtime but Vercel skips it during discovery.
    entry = Path(__file__).parent / "main.py"
    # Vercel can select server.py before the guarded main.py entry point.
    assert not entry.with_name("server.py").exists()
    assert any(
        isinstance(statement, ast.Assign)
        and any(isinstance(t, ast.Name) and t.id == "app" for t in statement.targets)
        for statement in ast.parse(entry.read_text(encoding="utf-8")).body
    )


@pytest.mark.parametrize("configured", [True, False])
def test_vercel_import(tmp_path, configured):
    env = {
        **os.environ,
        **settings(),
        "PYTHONPATH": str(Path(__file__).resolve().parent),
    }
    env.pop("PILOT_SQLITE_DEMO_PASSWORD", None)
    if not configured:
        env.pop("DATABASE_URL")
    # A fresh process catches import-time errors, wrong working directories and SQLite fallback.
    program = """
from fastapi.testclient import TestClient
from main import app
client = TestClient(app)
assert '/dashboard.js' in client.get('/').text
assert client.get('/pilot_service.py').status_code in (401, 503)
r = client.get('/api/pilot?route=/workspace')
assert 'no-store' in r.headers['cache-control']
assert 'DATABASE_URL' not in r.text
print(r.status_code)
"""
    result = subprocess.run(
        [sys.executable, "-c", program],
        env=env,
        cwd=tmp_path,
        text=True,
        capture_output=True,
        check=True,
    )
    assert result.stdout.strip() == ("401" if configured else "503")
    assert not list(tmp_path.glob("*.db"))


def test_auth_outage(monkeypatch):
    async def down(*args, **kwargs):
        raise server.AuthUnavailable()

    monkeypatch.setattr(server, "hosted", True)
    monkeypatch.setattr(server, "supabase", down)
    client = TestClient(server.app, headers={"X-Pilot": "dashboard"})
    assert client.post("/login", json={"password": "synthetic"}).status_code == 503
    client.cookies.set(server.session_name, "synthetic")
    assert client.get("/workspace").status_code == 503


@pytest.mark.skipif(
    os.getenv("PILOT_CI_POSTGRES") != "1", reason="Needs isolated CI PostgreSQL"
)
def test_postgres_race():
    url = "postgresql+psycopg://" + "postgres:ci@127.0.0.1:5432/pilot_ci"
    engines = [Engine(url), Engine(url)]
    assert not engines[0].all()
    ids = [
        e.submit(
            "instagram",
            dict(
                username=str(i),
                event_id=str(i),
                message="Founder needs website INR 5L in 3 weeks",
            ),
        )["lead_id"]
        for i, e in enumerate(engines)
    ]

    def choose(i):
        return engines[i].submit("reply", dict(event_id="pick", message="1"), ids[i])

    with ThreadPoolExecutor(2) as pool:
        list(pool.map(choose, range(2)))
    assert sum(bool(l["meeting"]) for l in Engine(url).all()) == 1
    assert all(choose(i)["replay"] for i in range(2))
