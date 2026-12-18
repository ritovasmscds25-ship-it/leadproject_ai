import { createRoot } from "react-dom/client";
import "./style.css";
import { useState, useEffect } from "react";
import {
  Navigation,
  LayoutDashboard,
  Users,
  MessagesSquare,
  ClipboardCheck,
  ChartColumn,
  Activity,
  ArrowUpRight,
  RefreshCw,
  LogOut,
  CalendarDays,
  Plus,
  Send,
  ChevronRight,
  Menu,
  X,
} from "lucide-react";
import samples from "../examples/input.json";

const pages = {
  Overview: LayoutDashboard,
  Simulator: MessagesSquare,
  CRM: Users,
  Review: ClipboardCheck,
  Evaluation: ChartColumn,
  Operations: Activity,
};
const kinds = ["Hot", "Warm", "Cold"];
const timestamp = (t) =>
  new Date(t * 1000).toLocaleString("en-IN", {
    timeZone: "Asia/Kolkata",
    day: "numeric",
    month: "short",
    hour: "numeric",
    minute: "2-digit",
  });
const slotTime = (s) => Date.parse(s.replace(" ", "T").replace(" UTC", ":00Z"));
const slot = (s) => timestamp(slotTime(s) / 1000) + " IST";
const who = (l) => l.name || l.contacts.username || "Lead " + l.id.slice(0, 6);
const state = (s) => s.replaceAll("_", " ").toLowerCase();
const fields = {
  need: "Project",
  timeline_days: "Deadline (days)",
  budget: "Budget",
  currency: "Currency",
  authority: "Role",
};
function calendar(key) {
  const start = slotTime(key);
  const stamp = (t) =>
    new Date(t).toISOString().replace(/[-:]/g, "").split(".")[0] + "Z";
  return (
    "https://calendar.google.com/calendar/render?" +
    new URLSearchParams({
      action: "TEMPLATE",
      text: "leadproject_ai consultation (demo)",
      dates: stamp(start) + "/" + stamp(start + 1800000),
      ctz: "Asia/Kolkata",
    })
  );
}
async function request(path, data) {
  const response = await fetch("/api/pilot?route=" + encodeURIComponent(path), {
    method: data ? "POST" : "GET",
    cache: "no-store",
    headers: { "Content-Type": "application/json", "X-Pilot": "dashboard" },
    body: JSON.stringify(data),
  });
  if (response.status === 503) {
    const { code } = (await response.json().catch(() => null)) || {};
    const messages = {
      reviewer_setup: "Reviewer sign-in is disabled. Set PILOT_SQLITE_DEMO_PASSWORD in Vercel to at least 24 characters with no surrounding spaces, then redeploy.",
      missing_assets: "The deployment is missing required files. Check the deployment logs and redeploy.",
      local_setup: "Set PILOT_STAFF_PASSWORD to at least 16 characters and restart the local server.",
    };
    throw new Error(messages[code] || "Service temporarily unavailable (503). Try again shortly.");
  }
  if (!response.ok)
    throw new Error(
      {
        401: path === "/login" ? "Incorrect email or password." : "Sign in with your staff credentials.",
        422: "Check your fields and try again.",
        409: "This record changed. Refresh and try again.",
      }[response.status] || `Service unavailable (HTTP ${response.status}). Check the server settings.`,
      { cause: response.status },
    );
  return response.json();
}
function Brand() {
  return (
    <div className="brand">
      <i>
        <Navigation size={21} fill="currentColor" />
      </i>
      leadproject_ai
    </div>
  );
}
function Rating({ lead }) {
  return (
    <span className={"pill " + lead.category}>
      {lead.category} · {lead.score}
    </span>
  );
}
function Thread({ lead: l, run, busy, demo }) {
  const [message, setMessage] = useState("");
  const reply = async (text) => {
    if (
      await run("/leads/" + l.id + "/reply", {
        message: text,
        event_id: crypto.randomUUID(),
      })
    )
      setMessage("");
  };
  return (
    <article>
      <div className="row">
        <h2>{who(l)}</h2>
        <Rating lead={l} />
      </div>
      <small>
        {state(l.status)} · {l.owner} · {Math.round(l.confidence * 100)}%
        confidence
      </small>
      <progress value={l.score} max="100" />
      <p>{l.reason}</p>
      {l.missing.length > 0 && (
        <p>Missing: {l.missing.map((k) => fields[k] || k).join(", ")}</p>
      )}
      <details>
        <summary>Evidence and score</summary>
        {Object.entries(l.facts).map(([k, v]) => (
          <p key={k}>
            <b>{fields[k] || k}</b> {v} · “{l.evidence[k]}”
          </p>
        ))}
        <pre>{JSON.stringify(l.points, null, 2)}</pre>
      </details>
      {l.history.map((h) => (
        <section key={h.event}>
          <small>
            {h.source} · {timestamp(h.time)} IST
          </small>
          <div className="bubble">{h.message || "Reply window closed"}</div>
          {h.scope_notice && <p>{h.scope_notice}</p>}
          {l.outbox
            .filter((a) => a.event === h.event && a.state === "sent")
            .map((a) => (
              <div className="bubble sent" key={a.key}>
                {a.body}
              </div>
            ))}
        </section>
      ))}
      {l.status === "BOOKING_PENDING" &&
        l.offered?.map((s, i) => (
          <button
            className="slot"
            disabled={busy}
            key={s}
            onClick={() => reply(String(i + 1))}
          >
            <CalendarDays />
            {slot(s)}
          </button>
        ))}
      {l.meeting && (
        <p>
          Booked · {slot(l.meeting.slot)}
          <br />
          <a target="_blank" rel="noreferrer" href={calendar(l.meeting.slot)}>
            Open Google Calendar draft ↗
          </a>
        </p>
      )}
      {l.status === "HUMAN_REVIEW" && (
        <p>Automation paused · {l.reviews.at(-1)?.reason}</p>
      )}
      {l.opted_out ? (
        <p>Customer opted out. Delivery is blocked.</p>
      ) : (
        <form
          className="row"
          onSubmit={(e) => {
            e.preventDefault();
            reply(message);
          }}
        >
          <input
            placeholder="Simulate a buyer reply"
            aria-label="Reply"
            value={message}
            onChange={(e) => setMessage(e.target.value)}
            maxLength={3000}
            required
          />
          <button disabled={busy} aria-label="Send reply">
            <Send />
          </button>
        </form>
      )}
      {demo && l.status === "AWAITING_REPLY" && (
        <button disabled={busy} onClick={() => run("/demo/advance", {})}>
          Advance all leads 24 hours
        </button>
      )}
    </article>
  );
}
const presets = [
  ["Hot", samples[0]],
  ["Warm", { username: "buyer", message: "Chatbot INR 25000 120 days" }],
  ["Cold", samples[2]],
  ["Unclear", { username: "visitor", message: "Hi" }],
  ["Handoff", { username: "owner", message: "Please connect me to a human" }],
  ["Guardrail", samples[3]],
];
function Simulator({ run, busy }) {
  const [index, choose] = useState(0),
    [channel, setChannel] = useState("website");
  const [identity, renew] = useState(() => crypto.randomUUID().slice(0, 8));
  const sample = presets[index][1],
    web = channel === "website";
  async function submit(e) {
    e.preventDefault();
    const data = Object.fromEntries(new FormData(e.target)),
      id = crypto.randomUUID();
    if (web) {
      data.submission_id = id;
      if (data.budget) {
        data.budget = Number(data.budget);
        data.currency = "INR";
      } else delete data.budget;
    } else data.event_id = id;
    if (await run("/webhooks/" + channel, data))
      renew(crypto.randomUUID().slice(0, 8));
  }
  return (
    <article>
      <h2>New enquiry</h2>
      <p>Choose an example or enter a synthetic lead.</p>
      <div className="tabs">
        {presets.map(([label, data], i) => (
          <button
            key={label}
            className={index === i ? "" : "soft"}
            onClick={() => {
              choose(i);
              setChannel(data.requirement ? "website" : "instagram");
            }}
          >
            {label}
          </button>
        ))}
      </div>
      <form key={index + channel + identity} onSubmit={submit}>
        <label>
          Channel
          <select value={channel} onChange={(e) => setChannel(e.target.value)}>
            <option value="website">Website form</option>
            <option value="instagram">Instagram DM</option>
          </select>
        </label>
        {web ? (
          <>
            <label>
              Full name
              <input
                required
                name="full_name"
                defaultValue={sample.full_name || "Demo buyer"}
              />
            </label>
            <label>
              Email
              <input
                name="email"
                type="email"
                required
                defaultValue={"buyer" + identity + "@example.com"}
              />
            </label>
            <label>
              Budget (INR)
              <input
                type="number"
                min="0"
                name="budget"
                defaultValue={sample.budget}
              />
            </label>
          </>
        ) : (
          <label>
            Username
            <input
              required
              name="username"
              defaultValue={(sample.username || "buyer") + "_" + identity}
            />
          </label>
        )}
        <label>
          Message
          <textarea
            name={web ? "requirement" : "message"}
            required
            maxLength={3000}
            defaultValue={sample.message || sample.requirement}
          />
        </label>
        <button disabled={busy}>
          Qualify lead <ArrowUpRight />
        </button>
      </form>
    </article>
  );
}
function LeadList({ rows, open }) {
  return (
    <article>
      <div className="row">
        <h2>Recent enquiries</h2>
        <small>{rows.length} leads</small>
      </div>
      {rows.map((l) => (
        <button key={l.id} className="item" onClick={() => open(l.id)}>
          <i>{who(l)[0].toUpperCase()}</i>
          <span>
            <b>{who(l)}</b>
            <small>
              {l.source} · {timestamp(l.updated)} IST
            </small>
          </span>
          <Rating lead={l} />
          <ChevronRight />
        </button>
      ))}
      {!rows.length && (
        <p>No matches yet. Try a different filter or simulate an enquiry.</p>
      )}
    </article>
  );
}
function Summary({ rows }) {
  const counts = kinds.map((k) => rows.filter((l) => l.category === k).length);
  const n = rows.length || 1;
  const delays = rows
    .flatMap((l) => {
      const a = l.outbox.find((x) => x.sent);
      return a ? [a.sent - l.created] : [];
    })
    .sort((a, b) => a - b);
  const median = delays.length
    ? (
        (delays[Math.floor(delays.length / 2)] +
          delays[Math.floor((delays.length - 1) / 2)]) /
        2
      ).toFixed(2) + "s"
    : "—";
  return (
    <>
      <div className="metrics">
        {Object.entries({
          "Total leads": rows.length,
          "Hot leads": counts[0],
          Meetings: rows.filter((l) => l.meeting).length,
          "Median reply": median,
        }).map(([k, v]) => (
          <article key={k}>
            <small>{k}</small>
            <strong>{v}</strong>
          </article>
        ))}
      </div>
      <article>
        <h2>Lead distribution</h2>
        <div className="bar">
          {counts.map((c, i) => (
            <div
              key={i}
              className={kinds[i]}
              style={{ width: (100 * c) / n + "%" }}
            />
          ))}
        </div>
        <div className="row">
          {kinds.map((k, i) => (
            <span key={k} className={"pill " + k}>
              {k} · {counts[i]}
            </span>
          ))}
        </div>
      </article>
    </>
  );
}
function Queue({ items, run, busy, open }) {
  return (
    <article>
      <h2>Human review</h2>
      {!items.length && <p>There are no open reviews.</p>}
      {items.map(([l, r]) => (
        <form
          key={r.id}
          onSubmit={(e) => {
            e.preventDefault();
            const data = Object.fromEntries(new FormData(e.target));
            data.action = e.nativeEvent.submitter.value;
            if (!data.label) delete data.label;
            run("/reviews/" + r.id + "/resolve", data);
          }}
        >
          <button type="button" className="item" onClick={() => open(l.id)}>
            {who(l)} <ChevronRight />
          </button>
          <b>
            {r.reason} · {r.state}
          </b>
          <label>
            Reviewer note
            <input name="rationale" required maxLength={500} />
          </label>
          <label>
            Corrected rating
            <select name="label">
              <option value="">Keep rating</option>
              {kinds.map((k) => (
                <option key={k}>{k}</option>
              ))}
            </select>
          </label>
          <div className="row">
            {r.state !== "accepted" && (
              <button disabled={busy} value="accept">
                Accept
              </button>
            )}
            <button disabled={busy} value="resolve">
              Resolve
            </button>
          </div>
        </form>
      ))}
    </article>
  );
}
function Home() {
  const [data, setData] = useState(null),
    [page, setPage] = useState("Overview"),
    [busy, setBusy] = useState(true),
    [error, setError] = useState(""),
    [selected, select] = useState(null),
    [query, search] = useState(""),
    [channel, filter] = useState(""),
    [date, since] = useState(""),
    [extra, setExtra] = useState(null),
    [menu, toggle] = useState(false);
  function resetSession() {
    setData(null);
    setExtra(null);
    go("Overview");
  }
  async function run(path, body, view = page) {
    setBusy(true);
    setError("");
    try {
      if (path) {
        const result = await request(path, body);
        if (path === "/logout") {
          resetSession();
          return true;
        }
        if (result.lead_id) select(result.lead_id);
      }
      const workspace = await request("/workspace");
      setData(workspace);
      if (["Operations", "Evaluation"].includes(view))
        setExtra(await request("/" + view.toLowerCase()));
      return true;
    } catch (e) {
      if (e.cause === 401) {
        resetSession();
      }
      if (path || e.cause !== 401) setError(e.message);
      return false;
    } finally {
      setBusy(false);
    }
  }
  useEffect(() => {
    run();
  }, []);
  function go(name) {
    toggle(false);
    setPage(name);
    setExtra(null);
    select(null);
    search("");
    filter("");
    since("");
    if (["Operations", "Evaluation"].includes(name)) run(null, null, name);
  }
  if (!data)
    return (
      <main className="login">
        <article>
          <Brand />
          <h1>Staff sign in</h1>
          <p>Manage enquiries and consultation bookings.</p>
          <form
            onSubmit={(e) => {
              e.preventDefault();
              run("/login", Object.fromEntries(new FormData(e.target)));
            }}
          >
            <label>
              Email
              <input
                type="email"
                name="email"
                autoComplete="username"
                required
              />
            </label>
            <label>
              Password
              <input
                type="password"
                name="password"
                required
                autoComplete="current-password"
              />
            </label>
            <button disabled={busy}>
              {busy ? "Connecting…" : "Sign in"}
              <ArrowUpRight />
            </button>
            {error && <p role="alert">{error}</p>}
          </form>
        </article>
      </main>
    );
  const { health, leads } = data,
    active = leads.find((l) => l.id === selected);
  const rows = leads.filter(
    (l) =>
      (!channel || l.history.some((h) => h.source === channel)) &&
      (!date ||
        new Date(l.created * 1000 + 19800000).toISOString().slice(0, 10) >=
          date) &&
      [who(l), l.category, state(l.status), l.id]
        .join(" ")
        .toLowerCase()
        .includes(query.toLowerCase()),
  );
  const items = leads.flatMap((l) =>
    l.reviews.filter((r) => r.state !== "resolved").map((r) => [l, r]),
  );
  const props = { run, busy };
  return (
    <>
      <aside className={menu ? "show" : ""}>
        <Brand />
        <small>WORKSPACE</small>
        {Object.entries(pages).map(([name, Icon]) => (
          <button
            disabled={busy}
            className={page === name ? "chosen" : ""}
            key={name}
            onClick={() => go(name)}
          >
            <Icon />
            {name}
            {name === "Review" && items.length > 0 && <b>{items.length}</b>}
          </button>
        ))}
        <footer>
          <small>
            {health.model} · {health.mode}
          </small>
          <p>Calendar and delivery simulated</p>
          <button disabled={busy} onClick={() => run("/logout", {})}>
            <LogOut />
            Sign out
          </button>
        </footer>
      </aside>
      <main>
        <header className="row">
          <button className="mobile" onClick={() => toggle(!menu)}>
            {menu ? <X /> : <Menu />}
          </button>
          <div>
            <small>SALES WORKSPACE / IST</small>
            <h1>{page}</h1>
          </div>
          <div className="row">
            <button
              className="soft"
              disabled={busy}
              aria-label="Refresh"
              onClick={() => run()}
            >
              <RefreshCw />
            </button>
            {page !== "Simulator" && (
              <button onClick={() => go("Simulator")} disabled={busy}>
                <Plus />
                New lead
              </button>
            )}
          </div>
        </header>
        <small>Synthetic data only · Messages and meetings are simulated</small>
        {health.temporary && (
          <p role="status">
            SQLite demo. Shared sample data may reset when the server restarts or
            switches instances.
          </p>
        )}
        {error && <p role="alert">{error}</p>}
        {busy && <p role="status">Updating workspace…</p>}
        {["Overview", "CRM"].includes(page) && (
          <>
            <div className="filters">
              <input
                value={query}
                aria-label="Search"
                placeholder="Search leads, ratings or status"
                onChange={(e) => search(e.target.value)}
              />
              <select
                aria-label="Channel"
                value={channel}
                onChange={(e) => filter(e.target.value)}
              >
                <option value="">All channels</option>
                <option value="website">Website</option>
                <option value="instagram">Instagram</option>
              </select>
              <input
                type="date"
                aria-label="From date IST"
                value={date}
                onChange={(e) => since(e.target.value)}
              />
            </div>
            {page === "Overview" && <Summary rows={rows} />}
          </>
        )}
        <div className="columns">
          <div>
            {["Overview", "CRM"].includes(page) && (
              <LeadList rows={rows} open={select} />
            )}
            {page === "Simulator" && <Simulator {...props} />}
            {page === "Review" && (
              <Queue items={items} open={select} {...props} />
            )}
            {page === "Operations" && extra && (
              <article>
                <h2>Delivery and processing</h2>
                <p>
                  {extra.replays} replays · {extra.failed_intake.length} failed
                  intakes
                </p>
                <pre>{JSON.stringify(extra, null, 2)}</pre>
              </article>
            )}
            {page === "Evaluation" && extra && (
              <article>
                <h2>Saved regression results</h2>
                <p>
                  50 synthetic cases per run. Qwen uses rules as well as model
                  extraction.
                </p>
                {Object.entries(extra).map(([name, m]) => (
                  <section key={name}>
                    <h3>{name}</h3>
                    {[
                      "accuracy",
                      "status",
                      "bookings",
                      "duplicates",
                      "safety",
                    ].map((k) => (
                      <div className="row" key={k}>
                        {k}
                        <b>{m[k].join(" / ")}</b>
                      </div>
                    ))}
                    <p>
                      Mean {m.mean_ms} ms · p95 {m.p95_ms} ms
                    </p>
                    <details>
                      <summary>All metrics</summary>
                      <pre>{JSON.stringify(m, null, 2)}</pre>
                    </details>
                  </section>
                ))}
              </article>
            )}
          </div>
          {active ? (
            <Thread
              key={active.id}
              lead={active}
              {...props}
              demo={health.demo}
            />
          ) : (
            !extra && (
              <article className="empty">
                <MessagesSquare size={36} />
                <h2>Conversation</h2>
                <p>
                  Choose a lead or simulate an enquiry to see the score, replies
                  and booking options.
                </p>
              </article>
            )
          )}
        </div>
      </main>
    </>
  );
}

createRoot(document.getElementById("root")).render(<Home />);
