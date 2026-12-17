import pytest
from qualification import Provider
from workflow import Engine


@pytest.mark.parametrize("message,status", [
    ("Do not send me any more messages", "OPTED_OUT"),
    ("Don't contact me again", "OPTED_OUT"),
    ("Message mat karo", "OPTED_OUT"),
    ("Please connect me to an agent", "HUMAN_REVIEW"),
    ("I would like to talk to a person", "HUMAN_REVIEW"),
    ("I'm unhappy with the website. Get me a manager", "HUMAN_REVIEW"),
])
def test_interruption(monkeypatch, message, status):
    e = Engine()
    lid = e.submit("instagram", dict(username="sample", event_id="a",
        message="Founder needs website INR 5L in 3 weeks"), dispatch=False)["lead_id"]
    monkeypatch.setattr(e.provider, "extract", lambda *args: pytest.fail("Unexpected extraction"))
    e.submit("reply", dict(event_id="b", message=message), lid)
    lead = e.all()[0]
    assert lead["status"] == status
    assert lead["outbox"][0]["state"] == "cancelled"


def test_empty_model_form(monkeypatch):
    p = Provider("ollama-v2")
    monkeypatch.setattr(p, "call", lambda *args: '{"facts":[]}')
    e = Engine(provider=p)
    e.submit("website", dict(submission_id="a", email="sample@example.com",
        requirement="Founder needs website in 3 weeks", budget=500000, currency="INR"))
    facts = e.all()[0]["facts"]
    assert facts["currency"] == "INR" and facts["budget"] == 500000
    assert facts["need"] == "website"


def test_form_timeout(monkeypatch):
    e = Engine()
    monkeypatch.setattr(e.provider, "extract", lambda *args: None)
    e.submit("website", dict(submission_id="a", email="sample@example.com",
        requirement="website", budget=500000, currency="INR"))
    lead = e.all()[0]
    assert lead["facts"]["currency"] == "INR"
    assert lead["status"] == "HUMAN_REVIEW" and not lead["outbox"]


def test_grounded_extra(monkeypatch):
    p = Provider("ollama-v2")
    monkeypatch.setattr(p, "call", lambda *args: '{"facts":[{"field":"need","value":"website","quote":"online store"}]}')
    e = Engine(provider=p)
    e.submit("instagram", dict(username="sample", event_id="a", message="I need an online store"))
    assert e.all()[0]["facts"]["need"] == "website"


@pytest.mark.parametrize("message", ["hi ??", "help please", "Kya haal hai?"])
def test_opening(message):
    e = Engine()
    e.submit("instagram", dict(username="sample", event_id="a", message=message))
    assert e.all()[0]["status"] == "AWAITING_REPLY"

