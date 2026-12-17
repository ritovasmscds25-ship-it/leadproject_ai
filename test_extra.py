import json
from pathlib import Path
import pytest
from qualification import Provider, offline, Extraction, validate
from workflow import Engine


def test_service_phrase():
    phrase = "website redesign"
    raw = json.dumps({"facts": [{"field": "need", "value": phrase, "quote": phrase}]})
    assert validate(raw, phrase)["need"] == ["website", phrase]
    with pytest.raises(ValueError):
        validate(raw.replace(phrase, "workflow automation", 1), phrase)
    with pytest.raises(ValueError):
        validate(raw.replace(phrase, "website and chatbot"), "website and chatbot")


def test_academic_project_is_not_a_service():
    raw = json.dumps({"facts": [
        {"field": "need", "value": "school project", "quote": "school project"},
        {"field": "budget", "value": "0", "quote": "free"},
    ]})
    assert validate(raw, "A free school project") == {"budget": [0, "free"]}
    with pytest.raises(ValueError):
        validate(raw, "A free website")


@pytest.mark.parametrize("variant", ["ollama-v1", "ollama-v2"])
def test_local_extraction(monkeypatch, variant):
    import httpx

    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    requests = []

    def local(url, **kwargs):
        assert url == "http://127.0.0.1:11434/api/chat"
        assert kwargs["trust_env"] is False and "headers" not in kwargs
        body = kwargs["json"]
        assert body["format"] == Extraction.model_json_schema()
        assert body["model"] == "qwen2.5:3b"
        requests.append(body)
        return httpx.Response(
            200, request=httpx.Request("POST", url),
            json=dict(
                message=dict(content="invalid" if len(requests) == 1 else offline("website")),
                prompt_eval_count=10, eval_count=5,
            ),
        )

    monkeypatch.setattr(httpx, "post", local)
    provider = Provider(variant)
    errors = []
    assert provider.extract("website", errors)["need"][0] == "website"
    assert len(errors) == 1 and provider.usage == [20, 10, 2, 0]
    assert "failed validation" in requests[1]["messages"][0]["content"]


def test_adapter(monkeypatch):
    monkeypatch.setenv("OPENAI_API_KEY", "test-placeholder")
    calls = []

    class Response:
        def raise_for_status(self):
            pass

        def json(self):
            return dict(
                usage=dict(prompt_tokens=10, completion_tokens=4),
                choices=[
                    dict(
                        message=dict(
                            content="bad" if len(calls) % 2 else offline("website")
                        )
                    )
                ],
            )

    def fake(url, **kwargs):
        calls.append(kwargs["json"])
        return Response()

    monkeypatch.setattr("httpx.post", fake)
    for prompt in ["v1", "v2"]:
        p = Provider(prompt)
        assert p.extract("website", [])["need"][0] == "website"
        assert p.usage == [20, 8, 2, 0]
        assert (
            calls[-1]["response_format"]["json_schema"]["schema"]
            == json.loads(Path("prompts/schema.json").read_text())
            == Extraction.model_json_schema()
        )
        assert "failed validation" in calls[-1]["messages"][0]["content"]
    assert calls[0]["messages"] != calls[2]["messages"]


def test_conflict():
    e = Engine()
    for i in ["1", "2"]:
        e.submit(
            "website",
            dict(
                submission_id=i,
                full_name="Same",
                requirement="website",
                phone="1234567" + i,
                email=i + "@example.org",
            ),
        )
    assert len(e.all()) == 2
    e.submit(
        "instagram",
        dict(
            username="test",
            event_id="3",
            message="STOP",
            phone="12345671",
            email="2@example.org",
        ),
    )
    assert all(l["opted_out"] and l["reviews"] for l in e.all())


def test_number_evidence():
    with pytest.raises(ValueError):
        validate(
            '{"facts":[{"field":"budget","value":"500000","quote":"INR 50"}]}', "INR 50"
        )
