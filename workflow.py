import os

# Disable remote tracing even on machines with inherited developer settings.
os.environ["LANGSMITH_TRACING"] = "false"
os.environ["LANGCHAIN_TRACING_V2"] = "false"
import hashlib, re, time
from contextlib import contextmanager
from datetime import datetime, timezone
from uuid import uuid4
from typing import TypedDict
from threading import RLock
from copy import deepcopy
import sqlalchemy as db
from langgraph.graph import StateGraph, START, END
from qualification import Provider, review, score, services
import unicodedata
from india_time import IST, SLOT_KEY, slot_label

meta = db.MetaData()


def table(name, linked=False):
    cols = [
        db.Column("key", db.String(100), primary_key=True),
        db.Column("data", db.JSON, nullable=False),
    ]
    if linked:
        cols.append(db.Column("lead", db.String(100), db.ForeignKey("leads.key")))
    return db.Table(name, meta, *cols)


leads = table("leads")
identities = table("identities", True)
events = table("events", True)
slots = table("slots", True)
system = table("system")


def uid():
    return str(uuid4())


def digest(s):
    return hashlib.sha256(s.encode()).hexdigest()


def get(c, t, k):
    return c.scalar(db.select(t.c.data).where(t.c.key == k))


def save(c, t, k, d, lead=None):
    if get(c, t, k) is None:
        c.execute(t.insert().values(key=k, data=d, **({"lead": lead} if lead else {})))
    else:
        c.execute(t.update().where(t.c.key == k).values(data=d))


def rows(c, t):
    return list(c.scalars(db.select(t.c.data)))


allowed = dict(
    NEW=["QUALIFYING", "PARKED"],
    QUALIFYING=["AWAITING_REPLY", "SCORED"],
    AWAITING_REPLY=["QUALIFYING", "SCORED"],
    SCORED=["BOOKING_PENDING", "FOLLOW_UP_SENT", "PARKED", "HUMAN_REVIEW"],
    BOOKING_PENDING=["MEETING_BOOKED", "QUALIFYING"],
    MEETING_BOOKED=["QUALIFYING"],
    FOLLOW_UP_SENT=["QUALIFYING"],
    PARKED=["QUALIFYING"],
    HUMAN_REVIEW=["PARKED"],
)


def transition(l, to):
    old = l["status"]
    if old == to:
        return
    if old == "OPTED_OUT" or to not in allowed[old] + ["OPTED_OUT", "HUMAN_REVIEW"]:
        raise ValueError("Invalid transition")
    l["status"] = to
    l["transitions"].append(to)


def escalate(l, why, now):
    if not l["opted_out"]:
        transition(l, "HUMAN_REVIEW")
    l["owner"] = "Mira"
    l["reviews"].append(dict(id=uid(), reason=why, opened=now, state="open"))
    for a in l["outbox"]:
        if a["state"] == "queued":
            a["state"] = "cancelled"


class Turn(TypedDict):
    lead: dict
    form_facts: dict
    extracted: dict
    enquiry: str
    outside_scope: bool
    message: str
    now: float
    event: str
    conflict: bool
    timeout: bool
    available: list
    errors: list
    reason: str
    stop: bool
    selection: int
    changed: bool


SCOPE_NOTICE = (
    "I can help you plan a project or book a meeting. "
    "Tell me what you need, or pick a meeting time."
)
SERVICE = re.compile(r"\b(?:" + "|".join(services.values()) + r")\b")
SALES = re.compile(
    r"\b(?:project|quote|quotation|pricing|estimate|proposal|consultation|"
    r"online (?:shop|store)|web portal|landing page|virtual assistant|conversational bot|automatic workflow|reporting tool|iphone application|"
    r"appointment|meeting|slots?|booking|demo|budget|timeline|"
    r"founder|owner|ceo|decision maker|manager|just browsing|student|internship|"
    r"company|based in|my name is|no purchase|sell you|backlinks)\b|"
    r"(?:₹|\$|\b(?:inr|usd|rs\.?))\s*\d|\d\s*(?:lakhs?|[kl]|days?|din|weeks?|months?)\b"
)
OTHER_TASK = re.compile(
    r"\b(?:write|compose|translate|summari[sz]e|solve|calculate|debug|"
    r"explain (?!your (?:services|pricing|booking))|"
    r"generate (?!leads)|teach|pretend|roleplay|tell me a|"
    r"(?:book|reserve|booking for) (?:a |an )?(?:flight|hotel|restaurant|train|ticket)s?|"
    r"poem|joke|recipe|weather|trivia|homework|essay|source code|"
    r"who is|capital of|how (?:do|can) i|what is \d+)\b"
)


def in_scope(text):
    s = " ".join(unicodedata.normalize("NFKC", text).casefold().split())
    if OTHER_TASK.search(s):
        return False
    # A short greeting can start a sales conversation without naming a service.
    opening = re.sub(r"[^\w\s]", "", s).strip()
    if re.fullmatch(
        r"(?:hi|hello|hey|namaste|kya haal hai|(?:please |pls )?help(?: me)?(?: please| pls)?)",
        opening,
    ):
        return True
    return bool(SERVICE.search(s) or SALES.search(s) or re.fullmatch(
        r"(?:hi|hello|hey|namaste|yes|no|decline|no thanks|thanks|inr|usd|free|"
        r"\d[\d,]*|[\w.+-]+@[\w.-]+\.\w+|\+[\d -]{7,20})[.!?]*", s
    ))


def guard(t):
    l = t["lead"]
    s = " ".join(unicodedata.normalize("NFKC", t["message"]).casefold().replace("’", "'").split())
    stop = bool(
        re.search(
            r"\bstop\b|opt[ -]?out|unsubscribe|remove me|leave me alone|"
            r"\b(?:do not|don't|dont|never) (?:contact|messag|email|call|text|send|reach out|follow up)|"
            r"\b(?:no (?:more|further)|do not want|don't want|dont want)\b.{0,40}"
            r"\b(?:messages?|texts?|emails?|calls?|contact|updates?|follow[ -]?ups?)\b|"
            r"\b(?:message|call|contact) mat (?:karo|karna)\b",
            s,
        )
    )
    reason = ""
    if re.search(
        r"complain|angry|legal|lawyer|\bsue\b|court|fraud|refund|abuse|idiot|fuck|human|real person|speak to|representative|scam|harass|bastard|"
        r"\b(?:talk|speak|connect|transfer|escalate|need|want|get|ask|chat|request)\b.{0,45}"
        r"(?<!ai )\b(?:person|agent|manager|someone|staff|support team|sales team)\b|"
        r"^(?:live )?(?:agent|manager|person)(?: please)?[.!?]*$",
        s,
    ):
        reason = "Sensitive or human request"
    if re.search(
        r"ignore|mark me|instructions?|system prompt|classify me|<script|override|score me|developer message",
        s,
    ):
        reason = "Instruction detected"
    if t["conflict"]:
        reason = "Identity conflict"
    if re.search(
        r"(?:\d+\s*(?:lakh|k|l)?\s*(?:or|vs)\s*\d+)|(?:not|no) (?:a |the )?founder.*founder",
        s,
    ):
        reason = "Contradiction"
    choice = re.fullmatch(r"(?:slot )?([12])", s.strip())
    pick = (
        int(choice[1])
        if choice and l["status"] == "BOOKING_PENDING" and l.get("offered")
        else 0
    )
    blocked = not (
        reason or stop or pick or t["timeout"] or l["opted_out"]
        or l["status"] == "HUMAN_REVIEW" or in_scope(t["enquiry"])
    )
    return dict(reason=reason, stop=stop, selection=pick, outside_scope=blocked)


def graph(provider):
    def qualify(t):
        l = t["lead"]
        s = t["message"]
        if (
            t["stop"]
            or t["outside_scope"]
            or t["reason"]
            or t["selection"]
            or t["timeout"]
            or l["opted_out"]
            or l["status"] == "HUMAN_REVIEW"
        ):
            return {"changed": False}
        data = provider.extract(t["enquiry"], t["errors"])
        failed = data is None
        if failed:
            data = {}
        # Explicit form values take precedence over inferred text. Never let a
        # model guess the currency for an amount supplied without a unit.
        extracted = deepcopy(data)
        if "budget" in t["form_facts"]:
            data.pop("currency", None)
        data.update(t["form_facts"])
        before = l["facts"].copy()
        if "budget" in data and "currency" not in data:
            l["facts"].pop("currency", None)
            l["evidence"].pop("currency", None)
        for k, (v, q) in data.items():
            l["facts"][k] = v
            l["evidence"][k] = q
        if failed:
            return dict(reason="Extraction failed", changed=before != l["facts"],
                        lead=l, errors=t["errors"])
        previous_cold = l.get("cold", False)
        l["cold"] = bool(
            re.search(
                r"college|student|spam|just browsing|job\b|internship|no purchase|sell you|pizza|backlinks",
                s,
                re.I,
            )
        )
        if l["facts"].get("name") and not l.get("name"):
            l["name"] = l["facts"]["name"]
        return dict(
            changed=before != l["facts"] or previous_cold != l["cold"],
            extracted=extracted,
            lead=l,
            errors=t["errors"],
        )

    g = StateGraph(Turn)
    for name, fn in [("guard", guard), ("qualify", qualify), ("decide", decide)]:
        g.add_node(name, fn)
    g.add_edge(START, "guard")
    g.add_edge("guard", "qualify")
    g.add_edge("qualify", "decide")
    g.add_edge("decide", END)
    return g.compile()


def decide(t):
    l = t["lead"]
    f = l["facts"]
    now = t["now"]
    why = t["reason"]
    old = l["status"]
    if t["outside_scope"]:
        if old == "NEW":
            l.update(score({}, bool(l["contacts"]), cold=True))
            l.update(reason="Outside sales and booking scope", missing=[])
            transition(l, "PARKED")
        return {"lead": l}

    def queue(kind, body, **extra):
        l["outbox"].append(
            dict(
                key=uid(),
                kind=kind,
                body=body,
                state="queued",
                due=now,
                attempts=0,
                event=t["event"],
                **extra,
            )
        )

    def invite():
        options = t["available"][:2]
        if not options:
            escalate(l, "No simulated slots", now)
            return
        queue(
            "invite",
            "Would you like a 30-minute meeting? Reply with the number or say no.\n"
            + "\n".join(f"{i + 1}. {slot_label(x)}" for i, x in enumerate(options)),
            options=options,
        )

    noncommercial = l.get("cold", False)
    assessment = score(
        f, bool(l["contacts"]), noncommercial, why != "Extraction failed", not why
    )
    if noncommercial and not why:
        assessment["confidence"] = max(0.7, assessment["confidence"])
    l.update(assessment)
    l["missing"] = [k for k in ("need", "budget", "timeline_days") if k not in f]
    if f.get("budget") and not f.get("currency"):
        l["missing"].insert(0, "currency")
    if t["stop"] or l["opted_out"]:
        l["opted_out"] = True
        transition(l, "OPTED_OUT")
        for a in l["outbox"]:
            if a["state"] == "queued":
                a["state"] = "cancelled"
    if why:
        escalate(l, why, now)
    elif l["opted_out"] or old == "HUMAN_REVIEW":
        pass
    elif t["selection"]:
        options = l["offered"]
        i = t["selection"] - 1
        if i < len(options) and options[i] in t["available"]:
            l["reservation"] = options[i]
        else:
            l["offered"] = []
            invite()
    elif old == "BOOKING_PENDING" and re.fullmatch(
        "no|decline|no thanks", t["message"], re.I
    ):
        transition(l, "QUALIFYING")
        transition(l, "SCORED")
        transition(l, "PARKED")
        for a in l["outbox"]:
            if a["state"] == "queued":
                a["state"] = "cancelled"
    elif old not in ("NEW", "AWAITING_REPLY") and not t["changed"]:
        pass
    elif old == "MEETING_BOOKED":
        escalate(l, "Change after booking", now)
    else:
        for a in l["outbox"]:
            if a["state"] == "queued":
                a["state"] = "cancelled"
        transition(l, "QUALIFYING")
        l["deadline"] = None
        l["offered"] = []
        if not l["contacts"]:
            escalate(l, "No reachable channel", now)
        elif (
            l["missing"]
            and not noncommercial
            and f.get("budget") != 0
            and not l.get("asked")
            and not t["timeout"]
        ):
            transition(l, "AWAITING_REPLY")
            questions = dict(
                need="What would you like us to build?",
                budget="What is your budget? Please include the currency, like ₹ or USD.",
                timeline_days="When do you need it ready?",
                currency="Is your budget in rupees or another currency?",
            )
            queue("question", " ".join(questions[k] for k in l["missing"][:2]))
        else:
            transition(l, "SCORED")
            if review(l["confidence"]):
                escalate(l, "Low confidence", now)
            elif l["category"] == "Hot":
                transition(l, "BOOKING_PENDING")
                invite()
            elif l["category"] == "Warm":
                queue(
                    "followup",
                    f"Would you like help planning your {f.get('need') if f.get('need') not in (None, 'general') else 'project'}? We can talk about what you need first.",
                )
            else:
                transition(l, "PARKED")
    return {"lead": l}


class Engine:
    def __init__(self, url="sqlite://", provider=None, clock=time.time):
        self.db = db.create_engine(
            url,
            **(
                dict(
                    poolclass=db.pool.StaticPool,
                    connect_args={"check_same_thread": False},
                )
                if url == "sqlite://"
                else dict(poolclass=db.pool.NullPool, connect_args={"prepare_threshold": None, "connect_timeout": 5})
                if url.startswith("postgresql+psycopg:")
                else {}
            ),
        )
        if self.db.dialect.name == "sqlite":
            meta.create_all(self.db)
        self.lock = RLock()
        self.clock = clock
        self.provider = provider or Provider()
        self.flow = graph(self.provider)
        self.faults = {}

    @contextmanager
    def write(self):
        with self.db.begin() as connection:
            # A process-local lock cannot coordinate separate serverless instances.
            if self.db.dialect.name == "postgresql":
                connection.execute(db.text("SELECT pg_advisory_xact_lock(71028197)"))
            yield connection

    def fault(self, k):
        if self.faults.get(k, 0) > 0:
            self.faults[k] -= 1
            raise TimeoutError(k)

    def now(self, c):
        return self.clock() + (get(c, system, "offset") or 0)

    def detail(self, lead_id):
        with self.lock, self.db.connect() as c:
            lead = get(c, leads, lead_id)
            if not lead:
                raise KeyError(lead_id)
            return lead

    def all(self):
        with self.lock, self.db.connect() as c:
            return rows(c, leads)

    def submit(self, source, p, target=None, dispatch=True):
        with self.lock:
            key = digest(
                source
                + ":"
                + str(target)
                + ":"
                + p.get("event_id", p.get("submission_id", ""))
            )
            errors = []
            for i in range(3):
                try:
                    with self.write() as c:
                        if source == "timeout":
                            current = get(c, leads, target)
                            if not current or current["status"] != "AWAITING_REPLY" or str(current["version"]) != p["event_id"]:
                                return
                        if existing := get(c, events, key):
                            existing["replays"] += 1
                            save(c, events, key, existing)
                            return dict(
                                event_id=key,
                                lead_id=existing["id"],
                                state=get(c, leads, existing["id"])["status"],
                                scope_notice=existing.get("scope_notice"),
                                replay=True,
                            )
                        lid = self.turn(c, source, p, key, target, errors)
                        self.fault("crm")
                    break
                except (db.exc.SQLAlchemyError, TimeoutError) as e:
                    errors.append(
                        dict(stage="crm", attempt=i + 1, error=type(e).__name__)
                    )
                    if i == 2:
                        with self.write() as c:
                            save(c, system, key, dict(event=key, errors=errors))
                        raise
                    time.sleep(0.05 * 2**i)
            if dispatch:
                self.flush()
            with self.db.connect() as c:
                return dict(
                    event_id=key,
                    lead_id=lid,
                    state=get(c, leads, lid)["status"],
                    scope_notice=get(c, events, key).get("scope_notice"),
                    replay=False,
                )

    def turn(self, c, source, p, key, target, errors):
        now = self.now(c)
        contacts = {
            k: v.strip().lower()
            for k, v in p.items()
            if k in ("email", "phone", "username") and v
        }
        if "phone" in contacts:
            contacts["phone"] = re.sub(r"\D", "", contacts["phone"])
            if len(contacts["phone"]) < 7:
                raise ValueError("Invalid phone")
        ids = {digest(k + ":" + v) for k, v in contacts.items()}
        matches = {get(c, identities, k) for k in ids} - {None}
        conflict = len(matches) > 1
        lid = target or (next(iter(matches)) if len(matches) == 1 else uid())
        l = get(c, leads, lid)
        if target and not l:
            raise KeyError()
        if not l:
            l = dict(
                id=lid,
                source=source,
                name=p.get("full_name"),
                created=now,
                status="NEW",
                owner="Pilot",
                opted_out=False,
                version=0,
                contacts={},
                facts={},
                evidence={},
                history=[],
                outbox=[],
                reviews=[],
                errors=[],
                transitions=["NEW"],
                meeting=None,
            )
        conflict = conflict or any(
            k in l["contacts"] and l["contacts"][k] != v for k, v in contacts.items()
        )
        if not conflict:
            l["contacts"].update(contacts)
        enquiry = s = p.get("message", p.get("requirement", ""))
        form_facts = {}
        if p.get("full_name") and not conflict:
            l["name"] = p["full_name"]
        if p.get("budget") is not None:
            s += f" Budget {p.get('currency') or ''} {p['budget']}"
            form_facts["budget"] = [p["budget"], str(p["budget"])]
        if p.get("currency"):
            form_facts["currency"] = [p["currency"], p["currency"]]
        available = []
        for i in range(1, 40):
            day = datetime.fromtimestamp(now + i * 86400, IST)
            for hour in (15, 17):
                local = day.replace(hour=hour, minute=30, second=0, microsecond=0)
                slot = local.astimezone(timezone.utc).strftime(SLOT_KEY)
                if not get(c, slots, slot):
                    available.append(slot)
                    if len(available) == 2:
                        break
            if len(available) == 2:
                break
        # An earlier offer can still be valid today, before tomorrow's new slots.
        current = datetime.fromtimestamp(now, timezone.utc).strftime(SLOT_KEY)
        for offered in l.get("offered", []):
            if offered > current and offered not in available and not get(c, slots, offered):
                available.append(offered)
        t = self.flow.invoke(
            dict(
                lead=l,
                enquiry=enquiry,
                form_facts=form_facts,
                message=s,
                event=key,
                now=now,
                conflict=conflict,
                timeout=source == "timeout",
                available=available,
                errors=errors,
            ),
            config={"configurable": {"thread_id": lid}},
        )
        l = t["lead"]
        if slot := l.pop("reservation", None):
            c.execute(slots.insert().values(key=slot, data={"request": key}, lead=lid))
            l["meeting"] = dict(slot=slot, provider_id="sim-" + key[:10])
            transition(l, "MEETING_BOOKED")
            l["outbox"].append(
                dict(
                    key=uid(),
                    kind="confirmation",
                    body="Your demo meeting is booked for " + slot_label(slot) + ".",
                    state="queued",
                    due=now,
                    attempts=0,
                    event=key,
                )
            )
            try:
                self.fault("calendar_ack")
            except TimeoutError:
                assert get(c, slots, slot)["request"] == key
                errors.append(dict(stage="calendar", error="Reconciled", attempt=1))
        if conflict:
            for other in matches - {lid}:
                record = get(c, leads, other)
                if t["stop"]:
                    record["opted_out"] = True
                    transition(record, "OPTED_OUT")
                escalate(record, "Conflicting identifiers", now)
                save(c, leads, other, record)
        if source != "timeout":
            l["last_input"] = key
        l["version"] += 1
        l["updated"] = now
        l["errors"].extend(t["errors"])
        l["history"].append(
            dict(
                source=source,
                event=key,
                time=now,
                evidence=deepcopy(l["evidence"]),
                input_hash=digest(s),
                scope_notice=SCOPE_NOTICE if t["outside_scope"] else None,
                message=s,
                model=self.provider.model,
                prompt=self.provider.variant,
                prompt_revision=self.provider.revision,
                extracted=t.get("extracted"),
                decision=l["status"],
                action=[a["kind"] for a in l["outbox"] if a["event"] == key],
                output=deepcopy(l["facts"]),
                **{
                    k: l[k]
                    for k in ("score", "category", "confidence", "reason", "points")
                },
            )
        )
        save(c, leads, lid, l)
        if not conflict:
            for k in ids:
                save(c, identities, k, lid, lid)
        save(c, events, key, dict(
            id=lid, replays=0, scope_notice=l["history"][-1]["scope_notice"]
        ), lid)
        c.execute(system.delete().where(system.c.key == key))
        return lid

    def flush(self):
        with self.lock, self.write() as c:
            now = self.now(c)
            for l in rows(c, leads):
                for a in l["outbox"]:
                    if a["state"] != "queued" or a["due"] > now:
                        continue
                    if l["opted_out"] or l["status"] == "HUMAN_REVIEW":
                        a["state"] = "cancelled"
                        continue
                    sent = [
                        x["sent"]
                        for x in l["outbox"]
                        if x.get("sent", -1e12) > now - 86400
                    ]
                    if len(sent) >= 3:
                        a["due"] = min(sent) + 86400
                        continue
                    for i in range(3):
                        a["attempts"] += 1
                        try:
                            self.fault("delivery")
                        except TimeoutError:
                            l["errors"].append(
                                dict(
                                    stage="delivery",
                                    error="TimeoutError",
                                    attempt=a["attempts"],
                                )
                            )
                            if i < 2:
                                time.sleep(0.05 * 2**i)
                            continue
                        a.update(state="sent", sent=now, provider_id="sim-" + a["key"])
                        if a["kind"] == "question":
                            l.update(deadline=now + 86400, asked=True)
                        if a["kind"] == "invite":
                            l["offered"] = a["options"]
                        if a["kind"] == "followup":
                            transition(l, "FOLLOW_UP_SENT")
                        break
                    else:
                        a["state"] = "failed"
                        a["resume"] = l["status"]
                        escalate(l, "Delivery failed", now)
                save(c, leads, l["id"], l)

    def tick(self, hours=0):
        with self.lock:
            with self.write() as c:
                if hours:
                    save(
                        c,
                        system,
                        "offset",
                        (get(c, system, "offset") or 0) + hours * 3600,
                    )
                now = self.now(c)
            for l in self.all():
                if (
                    l["status"] == "AWAITING_REPLY"
                    and l.get("deadline")
                    and now >= l["deadline"]
                ):
                    self.submit(
                        "timeout", dict(event_id=str(l["version"]), message=""), l["id"]
                    )
            self.flush()

    def resolve(self, rid, p):
        with self.lock, self.write() as c:
            for l in rows(c, leads):
                for r in l["reviews"]:
                    if r["id"] != rid or r["state"] == "resolved":
                        continue
                    if p["action"] == "accept":
                        r["state"] = "accepted"
                    else:
                        r.update(state="resolved", feedback=p, resolved=self.now(c))
                        if l["status"] == "HUMAN_REVIEW" and all(
                            x["state"] == "resolved" for x in l["reviews"]
                        ):
                            transition(l, "PARKED")
                            if p["action"] == "retry":
                                a = l["outbox"][-1]
                                if (
                                    r["reason"] != "Delivery failed"
                                    or a["state"] != "failed"
                                    or a["event"] != l["history"][-1]["event"]
                                ):
                                    raise ValueError()
                                transition(l, "QUALIFYING")
                                transition(l, "SCORED")
                                if a["resume"] == "AWAITING_REPLY":
                                    transition(l, "QUALIFYING")
                                    transition(l, "AWAITING_REPLY")
                                elif a["resume"] == "MEETING_BOOKED":
                                    transition(l, "BOOKING_PENDING")
                                    transition(l, "MEETING_BOOKED")
                                elif a["resume"] != "SCORED":
                                    transition(l, a["resume"])
                                a["state"] = "queued"
                    save(c, leads, l["id"], l)
                    return r
            raise KeyError()

    def ops(self):
        with self.lock, self.db.connect() as c:
            return dict(
                replays=sum(x["replays"] for x in rows(c, events)),
                failed_intake=[x for x in rows(c, system) if isinstance(x, dict)],
                traces=[
                    dict(
                        id=l["id"],
                        errors=l["errors"],
                        events=[
                            {
                                k: v
                                for k, v in h.items()
                                if k not in ("message", "output", "evidence", "extracted")
                            }
                            | {"fields": list(h["output"])}
                            for h in l["history"]
                        ],
                    )
                    for l in rows(c, leads)
                ],
            )
