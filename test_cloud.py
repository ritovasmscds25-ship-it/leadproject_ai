import pilot_service as server
from workflow import Engine


def test_demo_timeout(monkeypatch):
    clock = [100000]
    engine = Engine(clock=lambda: clock[0])
    monkeypatch.setattr(server, "engine", engine)
    monkeypatch.setattr(server, "demo", True)
    engine.submit("instagram", dict(event_id="hi", username="demo", message="Hi"))
    lead = engine.all()[0]
    server.advance()
    assert engine.all()[0]["status"] == "HUMAN_REVIEW"
    engine.submit(
        "timeout", {"event_id": str(lead["version"]), "message": ""}, lead["id"]
    )
    assert len(engine.all()[0]["reviews"]) == 1
