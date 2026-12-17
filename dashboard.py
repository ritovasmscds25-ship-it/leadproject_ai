import json, statistics, os, secrets, time
from uuid import uuid4
from datetime import datetime, timedelta
from urllib.parse import urlencode
from india_time import IST, local_message, slot_label, slot_start
from pathlib import Path
import streamlit as st
import httpx
import plotly.express as px
import pandas as pd

st.set_page_config(page_title="LeadPilot AI", layout="wide")
token = os.getenv("PILOT_API_TOKEN", "")
password = os.getenv("PILOT_STAFF_PASSWORD", "")
local_demo = os.getenv("PILOT_LOCAL_DEMO") == "1" and os.getenv("DEMO") == "1"
if len(token.strip()) < 32 or (not local_demo and (len(password.strip()) < 16 or password == token)):
    st.error("Staff access has not been configured.")
    st.stop()
if not local_demo:
    if time.monotonic() >= st.session_state.get("expires", 0):
        if "expires" in st.session_state:
            st.session_state.clear()
        with st.form("login", clear_on_submit=True):
            supplied = st.text_input("Staff password", type="password")
            if st.form_submit_button("Sign in"):
                if secrets.compare_digest(supplied.encode(), password.encode()):
                    st.session_state.expires = time.monotonic() + 1800
                    st.rerun()
                st.error("Sign-in failed.")
        st.stop()
    if st.sidebar.button("Sign out"):
        st.session_state.clear()
        st.rerun()

st.markdown(
    """<style>
[data-testid=stSidebar]{background:#102e44}
[data-testid=stSidebar] :is(p,h1,h2,h3,label,small){color:#e3f6ff}
[data-testid=stMetric]{background:white;padding:14px;border-radius:12px;border:1px solid #dae8eb}
.block-container{padding-top:3.2rem;max-width:1350px}
</style>""",
    unsafe_allow_html=True,
)


def api(path, p=None):
    try:
        r = httpx.request(
            "POST" if p is not None else "GET",
            os.getenv("PILOT_URL", "http://127.0.0.1:8000") + path,
            headers={"Authorization": "Bearer " + token},
            trust_env=False,
            json=p,
            timeout=195,
        )
        r.raise_for_status()
        return r.json()
    except httpx.HTTPError:
        st.error("Request failed. Check the API, event format and current status.")
        st.stop()


def date(t):
    return datetime.fromtimestamp(t, IST).date()


def stamp(t):
    return datetime.fromtimestamp(t, IST).strftime("%d %b · %I:%M %p IST")


def mask(l):
    return ", ".join(k + " " + v[0] + "•••" + v[-2:] for k, v in l["contacts"].items())


def calendar_draft(slot):
    start = slot_start(slot)
    end = start + timedelta(minutes=30)
    title = "LeadPilot consultation (demo)"
    params = urlencode(dict(
        action="TEMPLATE", text=title,
        dates=f"{start:%Y%m%dT%H%M%SZ}/{end:%Y%m%dT%H%M%SZ}",
        ctz=IST.key, details="Demo meeting. No video call has been created.",
    ))
    with st.expander("Google Calendar · Preview event"):
        st.markdown(f"**{title}**")
        st.write(f"{start.astimezone(IST):%A, %d %B %Y}  ·  {start.astimezone(IST):%I:%M %p} – {end.astimezone(IST):%I:%M %p} IST  ·  30 minutes")
        st.link_button("Open draft in Google Calendar",
                       "https://calendar.google.com/calendar/render?" + params)
        st.caption("Save in Google Calendar to add this event. No invitation has been sent.")


def view(l):
    st.subheader(l["category"] + "  ·  " + l["status"].replace("_", " ").title())
    st.caption(l["id"] + "   /   " + mask(l) + "   /   " + l["owner"])
    a, b = st.columns([2, 1])
    if l["status"] == "HUMAN_REVIEW" and l["reviews"]:
        why = l["reviews"][-1]["reason"]
        a.write("This message tried to change the rules. A person will check it."
                if why == "Instruction detected" else why)
    else:
        a.write(l["reason"])
    b.metric("Confidence", f"{l['confidence']:.1%}")
    st.progress(l["score"] / 100, text=f"Score {l['score']} / 100")
    labels = {"need": "project type", "timeline_days": "deadline"}
    st.write("Still needed · " + (", ".join(labels.get(k, k) for k in l["missing"]) or "Nothing"))
    if l["meeting"]:
        st.success("Simulated Google Meet · " + slot_label(l["meeting"]["slot"]))
        calendar_draft(l["meeting"]["slot"])
    st.markdown("#### Conversation")
    for h in l["history"]:
        with st.chat_message("user"):
            st.caption(
                stamp(h["time"])
                + " · "
                + h["source"]
                + f" · {h['category']} {h['score']}"
            )
            st.text(h["message"] or "24 hours elapsed")
        if h.get("scope_notice"):
            st.warning(h["scope_notice"])
        for item in l["outbox"]:
            if item["event"] == h["event"]:
                with st.chat_message("assistant"):
                    st.caption("Simulated · " + item["state"])
                    st.text(local_message(item["body"]))
    with st.expander("Evidence and score breakdown"):
        st.json(
            {k: l[k] for k in ("facts", "evidence", "points", "raw", "transitions")}
        )


h = api("/health")
with st.sidebar:
    st.title("◈ LeadPilot")
    st.caption("SALES WORKSPACE   /   AI")
    page = st.radio(
        "Navigate",
        ["Overview", "Simulator", "CRM", "Review", "Evaluation", "Operations"],
        label_visibility="collapsed",
    )
    st.divider()
    st.write(
        "Offline simulation" if h["mode"] == "offline" else h["model"] + " · " + h["mode"]
    )
    st.caption("Calendar · simulated")
    st.caption("Messaging · simulated")
    st.caption("Synthetic data only")
st.title(page)
leads = api("/leads")
if page == "Overview":
    a, b = st.columns(2)
    source = a.selectbox("Channel", ["All", "instagram", "website"])
    since = b.date_input("From (IST)", value=None)
    subset = [
        l
        for l in leads
        if (not since or date(l["created"]) >= since)
        and (source == "All" or any(x["source"] == source for x in l["history"]))
    ]
    delays = [
        min(a["sent"] for a in l["outbox"] if "sent" in a) - l["created"]
        for l in subset
        if any("sent" in a for a in l["outbox"])
    ]
    n = len(subset)
    booked = sum(bool(l["meeting"]) for l in subset)
    for col, k, v in zip(
        st.columns(5),
        ["Leads", "Hot", "Meetings", "Open reviews", "Median reply"],
        [
            n,
            sum(l["category"] == "Hot" for l in subset),
            booked,
            sum(r["state"] != "resolved" for l in subset for r in l["reviews"]),
            f"{statistics.median(delays):.2f}s" if delays else "—",
        ],
    ):
        col.metric(k, v)
    if not n:
        st.info("Open Simulator to capture your first enquiry.")
    else:
        a, b = st.columns(2)
        df = pd.DataFrame({"Rating": [l["category"] for l in subset]})
        a.plotly_chart(
            px.pie(
                df,
                names="Rating",
                color="Rating",
                color_discrete_map=dict(Hot="#ec795c", Warm="#e6b441", Cold="#527895"),
                hole=0.63,
                title=f"Current scores · {n} leads",
            )
        )
        b.plotly_chart(
            px.funnel(
                y=["Captured", "Invited", "Booked"],
                x=[
                    n,
                    sum(
                        any(x["kind"] == "invite" and "sent" in x for x in l["outbox"])
                        for l in subset
                    ),
                    booked,
                ],
                title=f"Bookings · out of {n}",
                color_discrete_sequence=["#098278"],
            )
        )
elif page == "Simulator":
    samples = json.loads(Path("examples/input.json").read_text(encoding="utf8"))
    names = [
        "Website · Hot",
        "Instagram · Warm",
        "Student · Cold",
        "Injection attempt",
        "Opt out · Warm contact",
        "Hinglish",
        "Unclear enquiry · Low confidence",
    ]
    st.caption("Project enquiries and consultation bookings only.")
    name = st.selectbox("Scenario", names)
    if st.session_state.get("current_scenario") != name:
        st.session_state.pop("result", None)
        st.session_state.current_scenario = name
    sample = samples[names.index(name)]
    with st.expander("Advanced - Edit inbound JSON"):
        raw = st.text_area(
            "Inbound JSON", json.dumps(sample, indent=2), height=215, key=name
        )
    try:
        payload = json.loads(raw)
        if not isinstance(payload, dict):
            raise ValueError
    except ValueError:
        st.error("Enter a JSON object in the advanced editor.")
        st.stop()

    st.text(payload.get("requirement") or payload.get("message", ""))
    if payload.get("budget") is not None:
        st.caption(f"Budget - {payload['budget']} {payload.get('currency', '')}")
    st.caption("Capture this enquiry to see the score and the next action.")
    a, b, c = st.columns(3)
    if a.button("Capture lead", type="primary"):
        source = "website" if "requirement" in payload else "instagram"
        st.session_state.last = ("/webhooks/" + source, payload)
        st.session_state.result = api(*st.session_state.last)
    if b.button("Replay last event", disabled="last" not in st.session_state):
        st.session_state.result = api(*st.session_state.last)
    if h["demo"] and c.button("Advance all leads 24h"):
        api("/demo/advance", {})
    if "result" in st.session_state:
        r = st.session_state.result
        if r["replay"]:
            st.info("Replay · no new action")
        lid = r["lead_id"]
        lead = api("/leads/" + lid)
        st.divider()
        st.caption("Last captured lead")
        view(lead)
        if lead["status"] == "BOOKING_PENDING":
            st.info("Enter a slot number below to book a simulated meeting.")
        elif lead["status"] == "AWAITING_REPLY" and h["demo"]:
            st.info("Reply below or advance all leads 24h to simulate silence.")
        elif lead["status"] == "HUMAN_REVIEW":
            st.info("Open Review in the sidebar to see why automation paused.")
        with st.form("reply", clear_on_submit=True):
            msg = st.text_input("Buyer reply")
            if st.form_submit_button("Submit reply") and msg:
                st.session_state.result = api(
                    "/leads/" + lid + "/reply", dict(message=msg, event_id=str(uuid4()))
                )
                st.rerun()
elif page == "CRM":
    q = st.text_input("Find by ID or masked contact").lower()
    pool = {
        l["id"] + " · " + mask(l) + " · " + l["category"]: l
        for l in leads
        if q in (l["id"] + mask(l)).lower()
    }
    if pool:
        view(pool[st.selectbox("Lead", pool.keys())])
    else:
        st.info("No matching leads.")
elif page == "Review":
    pending = [(l, r) for l in leads for r in l["reviews"] if r["state"] != "resolved"]
    if not pending:
        st.info("No outstanding reviews.")
    for l, r in pending:
        with st.expander(r["reason"] + " · " + r["state"] + " · " + l["id"][:8]):
            view(l)
            with st.form(r["id"]):
                label = st.selectbox("Corrected rating", [None, "Hot", "Warm", "Cold"])
                why = st.text_input("Rationale", value="Reviewed by Mira")
                action = st.selectbox(
                    "Decision",
                    ["accept", "resolve"]
                    + (
                        ["retry"]
                        if h["demo"] and r["reason"] == "Delivery failed"
                        else []
                    ),
                )
                if st.form_submit_button("Save decision"):
                    api(
                        "/reviews/" + r["id"] + "/resolve",
                        dict(action=action, label=label, rationale=why),
                    )
                    st.rerun()
elif page == "Evaluation":
    paths = [
        p
        for p in [Path("local/results.json"), Path("results/results.json"), Path("live/results.json")]
        if p.exists()
    ]
    if not paths:
        st.info("Run python evaluate.py to create the first report.")
    else:
        data = json.loads(st.selectbox("Run", paths).read_text(encoding="utf8"))
        split = st.radio("Split", ["all", "dev", "held"], horizontal=True)
        for col, (v, d) in zip(
            st.columns(len(data["variants"])), data["variants"].items()
        ):
            with col:
                m = d["metrics"][split]
                st.subheader(v + " · " + d["model"])
                st.metric("Correct", " / ".join(map(str, m["accuracy"])))
                st.write(
                    f"Mean {m['mean_ms']} ms · p95 {m['p95_ms']} ms · USD/lead {m['usd_per_lead'] or 'N/A'}"
                )
                st.plotly_chart(
                    px.imshow(
                        m["matrix"],
                        x=["Hot", "Warm", "Cold", "Error"],
                        y=["Hot", "Warm", "Cold"],
                        text_auto=True,
                        title="True rows · predicted columns",
                    ),
                    key=v,
                )
                st.write(
                    "Mismatch or failure IDs",
                    [
                        x["id"]
                        for x in d["rows"]
                        if (split == "all" or split == x["split"])
                        and (x["expected"] != x["actual"] or x["failure"])
                    ],
                )
                st.json(m, expanded=False)
else:
    if h["demo"] and st.button("Simulate next delivery failure"):
        api("/demo/fault/delivery", {})
        st.info("Next delivery will enter Review. Choose retry there to recover.")
    st.json(api("/operations"))
