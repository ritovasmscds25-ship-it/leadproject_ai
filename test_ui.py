from streamlit.testing.v1 import AppTest
from fastapi.testclient import TestClient
import api, httpx
from workflow import Engine


def test_dashboard(monkeypatch):
    e = Engine()
    monkeypatch.setattr(api, "engine", e)
    monkeypatch.setenv("PILOT_API_TOKEN", "x" * 32)
    monkeypatch.setenv("PILOT_LOCAL_DEMO", "1")
    monkeypatch.setenv("DEMO", "1")
    monkeypatch.setattr(api, "demo", True)
    with TestClient(api.app) as c:
        monkeypatch.setattr(
            httpx,
            "request",
            lambda method, url, **kw: c.request(
                method, "/" + url.split("/", 3)[3], json=kw["json"], headers=kw["headers"]
            ),
        )
        ui = AppTest.from_file("dashboard.py", default_timeout=30).run()
        ui.sidebar.radio[0].set_value("Simulator").run()
        for i in range(4):
            ui.selectbox[0].select_index(i).run()
            ui.button[0].click().run()
            assert not ui.exception
            if i == 0:
                ui.text_input[0].input("1")
                ui.button[3].click().run()
                assert any("05:30 PM IST" in t.value for t in ui.text)
                assert any("03:30 PM – 04:00 PM IST" in t.value for t in ui.markdown)
            if i == 1:
                ui.button[2].click().run()
        ui.button[1].click().run()
        assert e.ops()["replays"] == 1
        ui.selectbox[0].select("Unclear enquiry · Low confidence").run()
        ui.button[0].click().run()
        unclear = next(l for l in e.all() if l["status"] == "AWAITING_REPLY")
        assert [a["kind"] for a in unclear["outbox"]] == ["question"]
        ui.button[2].click().run()
        leads = {l["id"]: l for l in e.all()}
        flagged = leads[unclear["id"]]
        assert flagged["status"] == "HUMAN_REVIEW"
        assert flagged["reviews"][0]["reason"] == "Low confidence"
        assert len(flagged["outbox"]) == 1
        parked = next(l for l in leads.values() if l["status"] == "PARKED")
        assert not parked["reviews"] and not parked["outbox"]
        assert {l["status"] for l in e.all()} == {
            "MEETING_BOOKED",
            "FOLLOW_UP_SENT",
            "PARKED",
            "HUMAN_REVIEW",
        }
        for page in ["CRM", "Review", "Evaluation", "Operations", "Overview"]:
            ui.sidebar.radio[0].set_value(page).run()
            assert not ui.exception
