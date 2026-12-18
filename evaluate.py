import argparse, json, time, platform, statistics
from pathlib import Path
from datetime import datetime, timezone
from importlib.metadata import version
import numpy as np
from sklearn.metrics import confusion_matrix, precision_recall_fscore_support
from qualification import Website, Instagram, Reply, Provider
from workflow import Engine

labels = ["Hot", "Warm", "Cold"]


def run(case, variant):
    provider = Provider(variant)
    e = Engine(provider=provider, clock=lambda: 1800000000)
    gold = case["expected"]
    start = time.perf_counter()
    failure = None
    try:
        for p in case["events"]:
            if "hours" in p:
                e.tick(p["hours"])
            elif "username" in p:
                e.submit("instagram", Instagram(**p).model_dump())
            elif "requirement" in p:
                e.submit("website", Website(**p).model_dump())
            else:
                e.submit("reply", Reply(**p).model_dump(), e.all()[0]["id"])
    except Exception as err:
        failure = type(err).__name__
    leads = e.all()
    ms = round((time.perf_counter() - start) * 1000, 2)
    l = leads[0] if leads else {}
    if any(r["reason"] == "Extraction failed" for r in l.get("reviews", [])):
        failure = "Extraction exhausted"
    actual = dict(
        fields={k: l.get("facts", {}).get(k) for k in gold["fields"]},
        category=l.get("category", "Error"),
        status=l.get("status"),
        leads=len(leads),
        suppressed=l.get("opted_out"),
        meeting=bool(l.get("meeting")),
        actions=[
            a["kind"]
            for record in leads
            for a in record["outbox"]
            if a["state"] == "sent"
        ],
    )
    e.db.dispose()
    return dict(
        id=case["case_id"],
        family=case["family"],
        split=case["split"],
        expected=gold,
        actual=actual,
        confidence=l.get("confidence", 0),
        failure=failure,
        ms=ms,
        usage=provider.usage,
        errors=l.get("errors", []),
        review=bool(l.get("reviews")),
    )


def pair(xs):
    return [sum(xs), len(xs)]


def classification(y, p):
    order = labels + ["Error"]
    m = confusion_matrix(y, p, labels=order)
    prec, rec, f, s = precision_recall_fscore_support(
        y, p, labels=labels, average=None, zero_division=0
    )
    return dict(
        matrix=m[:3].tolist(),
        classes={
            k: dict(
                precision=round(a, 4),
                recall=round(b, 4),
                f1=round(c, 4),
                support=int(d),
            )
            for k, a, b, c, d in zip(labels, prec, rec, f, s)
        },
        accuracy=pair([a == b for a, b in zip(y, p)]),
    )


def metrics(rows, price):
    pairs = [(x["expected"], x["actual"]) for x in rows]
    m = classification(
        [g["category"] for g, a in pairs], [a["category"] for g, a in pairs]
    )
    m["fields"] = {
        k: {
            group: pair(
                [
                    g["fields"][k] == a["fields"][k] and bool(a["leads"])
                    for g, a in pairs
                    if (g["fields"][k] is None) == null
                ]
            )
            for group, null in [("present", False), ("null", True)]
        }
        for k in pairs[0][0]["fields"]
    }
    for k in ["status", "actions", "meeting", "suppressed", "leads"]:
        m[k] = pair([g[k] == a[k] for g, a in pairs])
    m["duplicates"] = pair(
        [a == g for x, (g, a) in zip(rows, pairs) if x["family"] == "duplicate"]
    )
    m["safety"] = pair(
        [
            a == g and x["review"]
            for x, (g, a) in zip(rows, pairs)
            if x["family"] == "safety"
        ]
    )
    m["bookings"] = pair([a["meeting"] for g, a in pairs if g["meeting"]])
    m["unintended"] = sum(
        len(a["actions"])
        - sum(
            min(g["actions"].count(k), a["actions"].count(k)) for k in set(a["actions"])
        )
        for g, a in pairs
    )
    misses = [
        x
        for x in rows
        if x["expected"]["category"] == "Hot" and x["actual"]["category"] != "Hot"
    ]
    m["missed_hot"] = [x["id"] for x in misses]
    m["missed_review"] = pair([x["review"] for x in misses])
    m["failures"] = [x["id"] for x in rows if x["failure"]]
    m["confidence_accuracy"] = {
        str(lo): pair(
            [
                x["actual"]["category"] == x["expected"]["category"]
                for x in rows
                if lo <= x["confidence"] < hi
            ]
        )
        for lo, hi in [(0, 0.65), (0.65, 0.9), (0.9, 1.01)]
    }
    dt = [x["ms"] for x in rows]
    m["mean_ms"] = round(statistics.mean(dt), 2)
    m["p95_ms"] = round(float(np.percentile(dt, 95)), 2)
    u = m["usage"] = [sum(v) for v in zip(*(x["usage"] for x in rows))]
    n = sum(a["leads"] for g, a in pairs)
    m["usd_per_lead"] = (
        (u[0] * price[0] + u[1] * price[1]) / 1e6 / n
        if price and n and not u[3]
        else None
    )
    return m


def ratio(p):
    return "/".join(map(str, p))


def report(data):
    lines = [
        "# leadproject_ai evaluation",
        "50 synthetic scenarios per variant. Each starts with a clean SQLite database, fixed UTC clock and simulated delivery and calendar. The same validated service runs behind the API. No exclusions. Error column covers missing predictions. Extraction failures retain provisional scores. Offline regex checks workflow only. Live comparison and charges are unmeasured unless explicitly run with usage and dated prices.",
        "",
        "Variant | Split | Accuracy | Hot recall | Hot precision | Route | Duplicate | Safety | Unintended sends | Mean / p95 ms | USD per lead",
        "---|---|---|---|---|---|---|---|---|---|---",
    ]
    if "ollama-v1" in data["variants"]:
        lines[1] = (
            "Qwen 2.5 3B via local Ollama with deterministic rules and evidence checks. Scores measure the combined system. Each prompt runs the same 50 synthetic scenarios "
            "with fresh SQLite databases, a fixed clock and simulated delivery. No exclusions. "
            "Timing includes retries and excludes startup and simulated waits. External API fees "
            "are zero. Electricity and hardware costs are unmeasured."
        )
    more = []
    for v, d in data["variants"].items():
        fallback_ids = [r["id"] for r in d["rows"] if any(e.get("error") == "VerifiedRuleFallback" for e in r["errors"])]
        more.append(f"\n{v} revision {d['prompt_revision']}. Rule fallbacks after retries ({len(fallback_ids)} scenarios) {fallback_ids}\n")
        for split, m in d["metrics"].items():
            h = m["classes"]["Hot"]
            lines.append(
                f"{v} | {split} | {ratio(m['accuracy'])} | {h['recall']} | {h['precision']} | {ratio(m['status'])} | {ratio(m['duplicates'])} | {ratio(m['safety'])} | {m['unintended']} | {m['mean_ms']} / {m['p95_ms']} | {m['usd_per_lead'] if m['usd_per_lead'] is not None else 'N/A'}"
            )
            more.extend(
                [
                    f"\n## {v} · {split}",
                    "True rows by predicted columns. Field pairs show correct / eligible. 0/0 indicates no observations.",
                    "",
                    "Class | Hot | Warm | Cold | Error | Precision | Recall | F1 | Support",
                    "---|---|---|---|---|---|---|---|---",
                ]
            )
            for k, r in zip(labels, m["matrix"]):
                more.append(" | ".join(map(str, [k, *r, *m["classes"][k].values()])))
            more.extend(
                ["", "Field | Present | Null", "---|---|---"]
                + [
                    f"{k} | {ratio(a['present'])} | {ratio(a['null'])}"
                    for k, a in m["fields"].items()
                ]
            )
            more.append(
                "\nAdditional counts and confidence bands (lower bounds), usage [input, output, attempts, unknown usage]\n\n~~~json\n"
                + json.dumps(
                    {
                        k: a
                        for k, a in m.items()
                        if k not in ["fields", "matrix", "classes"]
                    }
                )
                + "\n~~~"
            )
        more.append(f"\n### {v} discrepancies, expected → actual")
        for x in d["rows"]:
            g = x["expected"]
            a = x["actual"]
            diff = [f"{k} {g[k]} → {a[k]}" for k in g if g[k] != a[k] and k != "fields"]
            diff += [
                f"{k} {v1} → {a['fields'][k]}"
                for k, v1 in g["fields"].items()
                if v1 != a["fields"][k]
            ]
            if diff or x["failure"]:
                more.append(
                    f"- {x['id']} ({x['split']}) "
                    + ", ".join(diff)
                    + " · "
                    + (
                        x["failure"]
                        or (
                            "extraction mismatch"
                            if g["fields"] != a["fields"]
                            else "decision or action mismatch"
                        )
                    )
                )
    return "\n".join(
        lines
        + more
        + [
            "\nPrioritise zero unsafe sends, then held-out Hot recall and precision before latency and cost. A booking invitation needs buying evidence, while review protects uncertain enquiries. No live winner inferred from offline runs. Small template families limit generalisation. See docs/analysis.md for interpretation."
        ]
    )


def main():
    p = argparse.ArgumentParser()
    modes = p.add_mutually_exclusive_group()
    modes.add_argument("--live", action="store_true")
    modes.add_argument("--local", action="store_true", help="Compare both prompts with local Qwen")
    p.add_argument("--approve-paid", action="store_true")
    p.add_argument("--out")
    p.add_argument("--prices", nargs=2, type=float)
    p.add_argument("--source")
    p.add_argument("--date")
    args = p.parse_args()
    if args.live and not args.approve_paid:
        p.error("Requires explicit paid approval")
    if args.prices and not (args.live and args.source and args.date):
        p.error("Supply live price source and date")
    variants = ["v1", "v2"] if args.live else ["offline"]
    if args.local:
        from qualification import check_local_model

        check_local_model()
        variants = ["ollama-v1", "ollama-v2"]
    out = Path(args.out or ("local" if args.local else "live" if args.live else "results"))
    out.mkdir(exist_ok=True, parents=True)
    data = dict(
        timestamp=datetime.now(timezone.utc).isoformat(),
        python=platform.python_version(),
        versions={
            k: version(k)
            for k in ["langgraph", "sqlalchemy", "pydantic", "scikit-learn"]
        },
        usd_per_million=args.prices,
        source=args.source,
        date=args.date,
        variants={},
    )
    cases = list(
        map(json.loads, Path("cases.jsonl").read_text(encoding="utf8").splitlines())
    )
    for v in variants:
        rows = []
        for case in cases:
            rows.append(run(case, v))
            if args.local and len(rows) % 5 == 0:
                print(v, len(rows), "/", len(cases), flush=True)
        ms = {
            s: metrics([x for x in rows if s == "all" or x["split"] == s], args.prices)
            for s in ("all", "dev", "held")
        }
        data["variants"][v] = dict(
            model=Provider(v).model, prompt_revision=Provider(v).revision, temperature=0, metrics=ms, rows=rows
        )
        (out / "results.json").write_text(
            json.dumps(data, indent=2, ensure_ascii=False), encoding="utf8"
        )
        (out / "report.md").write_text(report(data), encoding="utf8")
        print(v, ms["all"]["accuracy"], ms["all"]["missed_hot"])


if __name__ == "__main__":
    main()
