from fastapi.testclient import TestClient
import pilot_service as server
from workflow import Engine


def test_vercel_routing(monkeypatch):
    monkeypatch.setattr(server, "hosted", True)
    monkeypatch.setattr(server, "demo", False)
    monkeypatch.setattr(server, "engine", Engine())
    monkeypatch.setenv("PILOT_STAFF_IDS", "staff-id")
    client = TestClient(server.app, base_url="https://example.test")
    endpoint = "/api/pilot?route="
    assert client.get(endpoint + "/workspace").status_code == 401
    assert client.post(endpoint + "/login").status_code == 403
    client.headers.update({"X-Pilot": "dashboard"})
    user = {"id": "other"}

    async def auth(path, **kwargs):
        if path == "user":
            assert kwargs["headers"]["Authorization"] == "Bearer test-session"
            return user
        return {"access_token": "test-session", "user": user}

    monkeypatch.setattr(server, "supabase", auth)
    creds = {"email": "staff@example.com", "password": "test"}
    assert client.post(endpoint + "/login", json=creds).status_code == 401
    user["id"] = "staff-id"
    login = client.post(endpoint + "/login", json=creds)
    assert (
        "HttpOnly" in login.headers["set-cookie"]
        and "Secure" in login.headers["set-cookie"]
    )
    assert client.get(endpoint + "/workspace").json()["leads"] == []
    assert client.post(endpoint + "/demo/advance").status_code == 403
    assert client.get(endpoint + "/evaluation").json()["offline"]["accuracy"] == [
        50,
        50,
    ]
    user["id"] = "removed"
    assert client.get(endpoint + "/workspace").status_code == 401
    client.post(endpoint + "/logout")
    assert not client.cookies


def test_scheduled_job(monkeypatch):
    clock = [100000]
    engine = Engine(clock=lambda: clock[0])
    monkeypatch.setattr(server, "engine", engine)
    monkeypatch.setenv("CRON_SECRET", "a" * 32)
    engine.submit("instagram", dict(event_id="hi", username="demo", message="Hi"))
    lead = engine.all()[0]
    clock[0] += 86401
    c = TestClient(server.app)
    assert c.get("/api/pilot").status_code == 401
    c.headers["Authorization"] = "Bearer " + "a" * 32
    assert c.get("/api/pilot").status_code == 200
    assert engine.all()[0]["status"] == "HUMAN_REVIEW"
    engine.submit(
        "timeout", {"event_id": str(lead["version"]), "message": ""}, lead["id"]
    )
    assert len(engine.all()[0]["reviews"]) == 1


def test_postgres_driver():
    e = Engine("postgresql+psycopg://localhost/test")
    assert e.db.dialect.name == "postgresql"
    assert e.db.pool.__class__.__name__ == "NullPool"
