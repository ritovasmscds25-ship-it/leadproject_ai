import ast
import os
from pathlib import Path
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

import pytest
from deployment import problems
from workflow import Engine


def settings():
    return {"VERCEL": "1", "PILOT_SQLITE_DEMO_PASSWORD": "x" * 32}


def test_sqlite_reviewer(tmp_path):
    key = "PILOT_SQLITE_DEMO_PASSWORD"
    assert key in problems({key: "short"})
    env = {**os.environ, **settings(), "TMPDIR": str(tmp_path), "PILOT_PROMPT": "v2",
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
assert c.get("/api/pilot").status_code == 404
assert c.get(url + "/evaluation").json()["offline"]["accuracy"] == [50, 50]
assert c.post(url + "/demo/advance", json={}).status_code == 200
c.post(url + "/logout")
assert c.get(url + "/workspace").status_code == 401
"""
    subprocess.run([sys.executable, "-c", program], cwd=tmp_path, env=env, check=True)
    assert (tmp_path / "leadproject-review.db").is_file()


def test_settings():
    assert not problems(settings())
    for password in ("", "short", " " + "a" * 30):
        assert problems({"PILOT_SQLITE_DEMO_PASSWORD": password}) == ["PILOT_SQLITE_DEMO_PASSWORD"]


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
    env["TMPDIR"] = str(tmp_path)
    if not configured:
        env.pop("PILOT_SQLITE_DEMO_PASSWORD")
    # A fresh process catches import-time errors, wrong working directories and configuration failures.
    program = """
from fastapi.testclient import TestClient
from main import app
client = TestClient(app)
assert '/dashboard.js' in client.get('/').text
assert client.get('/pilot_service.py').status_code in (401, 503)
r = client.get('/api/pilot?route=/workspace')
assert 'no-store' in r.headers['cache-control']
assert 'PILOT_SQLITE_DEMO_PASSWORD' not in r.text
if r.status_code == 503:
    assert r.json()["code"] == "reviewer_setup"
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
    assert (tmp_path / "leadproject-review.db").exists() == configured


def test_sqlite_race(tmp_path):
    url = "sqlite:///" + (tmp_path / "booking.db").as_posix()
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
