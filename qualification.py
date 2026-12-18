import re, os, time
import hashlib
from pathlib import Path
import httpx
from typing import Literal
from pydantic import BaseModel, ConfigDict, Field


class Input(BaseModel):
    model_config = ConfigDict(
        extra="forbid", str_strip_whitespace=True, str_min_length=1, str_max_length=3000
    )
    email: str | None = Field(None, pattern=r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
    phone: str | None = Field(None, pattern=r"^\+?[\d -]{7,20}$")
    full_name: str | None = None


class Website(Input):
    submission_id: str
    requirement: str
    budget: int | None = Field(None, ge=0)
    currency: str | None = Field(None, pattern="^[A-Z]{3}$")


class Instagram(Input):
    event_id: str
    username: str
    message: str


class Reply(BaseModel):
    event_id: str = Field(min_length=1, max_length=120, pattern=r"\S")
    message: str = Field(min_length=1, max_length=3000, pattern=r"\S")


class Fact(BaseModel):
    model_config = ConfigDict(extra="forbid")
    field: Literal[
        "need",
        "budget",
        "currency",
        "timeline_days",
        "authority",
        "company",
        "location",
        "email",
        "phone",
        "name",
    ]
    value: str
    quote: str


class Extraction(BaseModel):
    model_config = ConfigDict(extra="forbid")
    facts: list[Fact]


services = {
    "chatbot": r"chat\s*bot|chatbt",
    "website": r"web\s*site|websit\b|ecommerce",
    "mobile app": r"mobile app|android app|ios app|app(?:lication)? for (?:android|ios|mobile)",
    "analytics": "analytics|dashboard",
    "automation": "automation|automate",
    "general": "software|tech services",
}


def offline(s):
    facts = []

    def add(k, v, q):
        facts.append(dict(field=k, value=str(v), quote=q))

    for name, pattern in services.items():
        if m := re.search(pattern, s, re.I):
            if not re.search(
                r"(?:no|don't need|not|don't want)(?: a)?\s*$", s[: m.start()], re.I
            ):
                add("need", name, m[0])
                break
    m = re.search(
        r"(?:(?:budget(?: is)?\s*[:=]?\s*)?(?:INR|₹|USD|\$|Rs\.?)\s*[\d,]+(?:\.\d+)?\s*(?:lakhs?|l\b|k\b)?|[\d,]+(?:\.\d+)?\s*(?:lakhs?|l\b|k\b)|budget(?: is)?\s*[:=]?\s*[\d,]+)",
        s,
        re.I,
    )
    if m and not re.search(r"\b(?:not|no)\s*$", s[: m.start()], re.I):
        q = m[0].strip().rstrip(",")
        n = float(re.search(r"[\d.]+", q.replace(",", ""))[0])
        lakh = re.search("l(akh[s]?)?$", q, re.I)
        add(
            "budget",
            int(n * (100000 if lakh else 1000 if q.lower().endswith("k") else 1)),
            q,
        )
        if re.search(r"USD|\$", q, re.I):
            add("currency", "USD", q)
        elif lakh or re.search("₹|INR|Rs", q, re.I):
            add("currency", "INR", q)
    elif re.search(r"\bfree\b", s, re.I) and not re.search("not free", s, re.I):
        add("budget", 0, re.search("free", s, re.I)[0])
    if m := re.search(r"(\d+)\s*(days?|din|weeks?|months?)", s, re.I):
        if not re.search(r"not (within )?$", s[: m.start()], re.I):
            add(
                "timeline_days",
                int(m[1]) * {"w": 7, "m": 30}.get(m[2][0].lower(), 1),
                m[0],
            )
    for k, p in [
        ("none", "no authority|not (?:a |the )?(?:founder|decision maker|owner)"),
        ("buyer", r"\b(?:founder|owner|CEO|I own|decision maker)\b"),
        ("influencer", "manager|recommend"),
    ]:
        if m := re.search(p, s, re.I):
            add("authority", k, m[0])
            break
    for k, p in dict(
        company=r"company[: ]+([\w &-]+)",
        location=r"(?:based in|location[: ])\s*([a-z ]+)",
        email=r"([\w.+-]+@[\w.-]+\.\w+)",
        phone=r"(\+\d{9,15})",
        name=r"my name is ([a-z ]+)",
    ).items():
        if m := re.search(p, s, re.I):
            add(k, m[1].strip(), m[0])
    return Extraction(facts=facts).model_dump_json()


def validate(raw, s):
    return validate_facts(Extraction.model_validate_json(raw), s)


def validate_facts(extraction, s):
    result = {}
    for f in extraction.facts:
        k, v, q = f.field, f.value, f.quote
        if not q.strip() or q not in s or k in result or not v.strip():
            raise ValueError()
        if k in ("budget", "timeline_days"):
            if not v.isdigit() or len(v) > 12:
                raise ValueError()
            v = int(v)
            local = Extraction.model_validate_json(offline(q))
            for fact in local.facts:
                if fact.field == k and int(fact.value) != v:
                    raise ValueError()
            if v and not re.search(r"\d|one|two|three|next|tomorrow", q, re.I):
                raise ValueError()
        elif k == "need":
            if v not in services:
                # Small models sometimes return the full service phrase.
                # Only shorten a verbatim phrase with one unambiguous match.
                matches = [name for name, pattern in services.items() if re.search(pattern, v, re.I)]
                # A quoted school project describes the setting, not a service.
                # Discard only this unsupported label and still check the other facts.
                if not matches and v in q and re.fullmatch(
                    r"(?:school|college|student|university|academic) project", v, re.I
                ):
                    continue
                if v.casefold() not in q.casefold() or len(matches) != 1:
                    raise ValueError()
                v = matches[0]
        elif k == "authority":
            if v not in ("buyer", "influencer", "none"):
                raise ValueError()
        elif k == "currency":
            if not re.fullmatch("[A-Z]{3}", v):
                raise ValueError()
        elif v not in q:
            raise ValueError()
        result[k] = [v, q]
    return result


def supported_extra(key, value, quote, text):
    """Allow grounded paraphrases beyond the offline reader's vocabulary."""
    before = text[:text.index(quote)]
    if re.search(r"\b(?:no|not|never|don't|do not)\b[^.,!?]{0,24}$", before + quote, re.I):
        return False
    if key == "currency":
        return bool(re.search(rf"\b{re.escape(value)}\b", quote))
    if key == "budget":
        return str(value) in re.findall(r"\d+", quote.replace(",", "")) and bool(
            re.search(r"rupees|dollars|spend|afford|price", quote, re.I)
        )
    if key == "timeline_days":
        return (value == 1 and "tomorrow" in quote.lower()) or (
            value == 7 and "next week" in quote.lower()
        )
    aliases = {
        "website": r"online (?:shop|store)|web portal|landing page",
        "chatbot": r"virtual assistant|conversational bot",
        "automation": r"streamline|automatic workflow",
        "analytics": r"data analysis|reporting tool",
        "mobile app": r"smartphone|iphone application",
        "general": r"digital solution|IT project",
        "buyer": r"director|approve (?:the )?(?:budget|purchase)|proprietor",
        "influencer": r"advise|shortlist",
        "none": r"without authority",
    }
    return value in aliases and bool(re.search(aliases[value], quote, re.I))


OLLAMA_URL = os.getenv("OLLAMA_URL", "http://127.0.0.1:11434/api").rstrip("/")
LOCAL_MODEL = "qwen2.5:3b"


def check_local_model():
    try:
        print("Loading Qwen in Ollama. First startup may take a few minutes.", flush=True)
        response = httpx.post(
            OLLAMA_URL + "/generate",
            json=dict(model=LOCAL_MODEL, stream=False, options=dict(num_ctx=4096), keep_alive="15m"),
            trust_env=False, timeout=300,
        )
        response.raise_for_status()
    except httpx.HTTPError as error:
        raise SystemExit(f"Ollama startup failed ({error}). Start Ollama and run: ollama pull {LOCAL_MODEL}") from None


class Provider:
    def __init__(self, variant="offline"):
        self.variant = variant
        self.usage = [0, 0, 0, 0]
        if variant == "offline":
            self.model = self.revision = "regex-2"
            return
        self.local = variant in ("ollama-v1", "ollama-v2")
        if self.local:
            self.model = LOCAL_MODEL
        elif variant in ("v1", "v2") and os.getenv("OPENAI_API_KEY"):
            self.model = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
        else:
            raise ValueError("Missing key or invalid prompt")
        version = variant.removeprefix("ollama-")
        self.prompt = (Path(__file__).parent / f"prompts/{version}.txt").read_text(encoding="utf8").strip()
        self.prompt += "\n" + (Path(__file__).parent / "prompts/scope.txt").read_text(encoding="utf8").strip()
        if self.local:
            self.prompt += "\n" + (Path(__file__).parent / "prompts/local.txt").read_text(encoding="utf8").strip()
        self.revision = hashlib.sha256(self.prompt.encode()).hexdigest()[:16]

    def call_local(self, messages):
        response = httpx.post(
            OLLAMA_URL + "/chat",
            trust_env=False,
            timeout=60,
            json=dict(
                model=self.model,
                keep_alive="15m",
                messages=messages,
                stream=False,
                format=Extraction.model_json_schema(),
                options=dict(temperature=0, num_ctx=4096, num_predict=650),
            ),
        )
        response.raise_for_status()
        data = response.json()
        if "prompt_eval_count" in data and "eval_count" in data:
            self.usage[0] += data["prompt_eval_count"]
            self.usage[1] += data["eval_count"]
            self.usage[3] -= 1
        return data["message"]["content"]

    def call(self, s, repair):
        if self.variant == "offline":
            return offline(s)
        self.usage[2] += 1
        self.usage[3] += 1
        prompt = self.prompt
        if repair:
            prompt += " Previous answer failed validation. Check exact quotes, allowed values and integer units."
        messages = [dict(role="system", content=prompt), dict(role="user", content=s)]
        if self.local:
            return self.call_local(messages)
        r = httpx.post(
            "https://api.openai.com/v1/chat/completions",
            headers={"Authorization": "Bearer " + os.environ["OPENAI_API_KEY"]},
            timeout=15,
            json=dict(
                model=self.model,
                temperature=0,
                max_completion_tokens=650,
                messages=messages,
                response_format=dict(
                    type="json_schema",
                    json_schema=dict(
                        name="qualification",
                        strict=True,
                        schema=Extraction.model_json_schema(),
                    ),
                ),
            ),
        )
        r.raise_for_status()
        d = r.json()
        if u := d.get("usage"):
            self.usage[0] += u["prompt_tokens"]
            self.usage[1] += u["completion_tokens"]
            self.usage[3] -= 1
        return d["choices"][0]["message"]["content"]

    def extract(self, s, errors):
        fallback = None
        for i in range(3):
            try:
                raw = self.call(s, i)
                if self.variant == "offline":
                    return validate(raw, s)
                # Only a schema-valid reply qualifies for evidence recovery.
                extraction = Extraction.model_validate_json(raw)
                explicit = validate(offline(s), s)
                if "need" in explicit or explicit.get("budget", [None])[0] == 0:
                    fallback = explicit
                result = validate_facts(extraction, s)
                for key in ("budget", "timeline_days", "currency", "authority", "need"):
                    if key in result and key not in explicit:
                        value, quote = result[key]
                        if not supported_extra(key, value, quote, s):
                            result.pop(key)
                return {**result, **explicit}
            except Exception as e:
                errors.append(
                    dict(stage="extraction", attempt=i + 1, error=type(e).__name__)
                )
                if i < 2:
                    time.sleep(0.05 * 2**i)
        if fallback is not None:
            errors.append(dict(stage="extraction", error="VerifiedRuleFallback", attempt=3))
        return fallback


def category(points):
    if points >= 75:
        return "Hot"
    if points >= 40:
        return "Warm"
    return "Cold"


def review(confidence):
    return confidence < 0.65


def budget_points(amount, currency):
    if amount == 0:
        return 0
    if amount is None or currency != "INR":
        return 8  # Unknown purchasing power. Never assume an exchange rate.
    if amount >= 300_000:
        return 25
    if amount >= 100_000:
        return 20
    if amount >= 50_000:
        return 12
    return 5


def timeline_points(days):
    if days is None or days > 90:
        return 5
    if days <= 30:
        return 20
    if days <= 60:
        return 15
    return 10


def score(f, reachable, cold=False, valid=True, consistent=True):
    """Add the six sales signals, apply caps, then assess evidence quality."""
    need = f.get("need")
    if not need:
        need_points, fit_points = 0, 0
    elif need == "general":
        need_points, fit_points = 15, 5
    else:
        need_points, fit_points = 25, 10

    points = dict(
        need=need_points,
        budget=budget_points(f.get("budget"), f.get("currency")),
        timeline=timeline_points(f.get("timeline_days")),
        authority={"buyer": 15, "influencer": 8, "none": 0}.get(f.get("authority"), 5),
        fit=fit_points,
        contact=5 if reachable else 0,
    )
    raw = sum(points.values())
    total = raw
    details = [need if need and need != "general" else "Project details unclear"]
    if f.get("budget") is not None:
        details.append(f"budget {f.get('currency', '')} {f['budget']:,}".replace("  ", " "))
    if "timeline_days" in f:
        details.append(f"needed in {f['timeline_days']} days")
    if f.get("authority") == "buyer":
        details.append("can approve the project")
    reason = " · ".join(details)
    if cold or f.get("budget") == 0:
        total = min(raw, 39)
        reason = ("The buyer asked for free work." if f.get("budget") == 0
                  else "This message shows no clear plan to buy.")
    elif not need or need == "general":
        total = min(raw, 74)
        reason += ". We need a clear project request before offering a meeting."

    known = sum(k in f for k in ("need", "budget", "authority", "timeline_days"))
    confidence = 0.35 * bool(f) + 0.075 * known + 0.2 * valid + 0.15 * consistent
    return dict(
        category=category(total),
        score=total,
        raw=raw,
        points=points,
        confidence=round(confidence, 3),
        rubric="1",
        reason=reason,
    )
