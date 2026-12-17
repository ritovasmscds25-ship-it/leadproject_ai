# Reproducible evaluation

Create 50 distinct labelled synthetic scenarios in JSONL. Use 10 clearly Hot, 10 Warm, 10 Cold, 6 incomplete, 5 duplicates/replays, 5 adversarial/sensitive and 4 noisy. Include multi-event conversations, Hinglish, mixed currency formats, emoji, opt-out, complaints and a human request. Use examples/input.json only as starter payloads. Generate additional independent cases.

Each row needs case_id, family, split, ordered events, simulated time advances and expected fields including explicit nulls, category, route, unique lead count, action counts, suppression and meeting state. Label before running the workflow. Keep related variants in the same split. Use 35 development and 15 held-out cases with all sales classes represented. Keep gold labels away from prompts and runtime logic.

Provide a CLI for offline smoke tests and live prompt comparison. Reset storage, clock and fake tools between variants. Preserve state within a scenario. Run both prompts through the entire application on identical cases with the same model, settings, scoring and seeds where supported. Record versions, token counts and duration. Offline fixtures test plumbing only. Do not present them as LLM comparisons.

Produce machine-readable results.json, readable report.md and charts for each run. Separate development and held-out metrics. Include the following.

- Hot/Warm/Cold confusion matrix with true rows and predicted columns, accuracy, per-class precision, recall, F1 and support. Hot recall = true Hot found / all true Hot. Report missed Hot IDs and review coverage separately. State exclusions and count failures. Do not silently drop errors.
- Field accuracy per field after currency and date normalisation. Separate present values from correct nulls. Route accuracy, duplicate correctness, unintended sends, safety and booking outcomes. Report numerators and denominators.
- Mean and p95 processing time excluding simulated waiting. Cost per unique lead = total input and output charges including retries divided by unique leads. Store price source, date, units and model. Unknown costs remain unavailable.
- Compare prompt versions side by side. Prioritise safety, Hot recall and usable precision, then cost and latency. Analyse actual errors by ID, expected vs actual, cause, fix and regression result. Tune on development only. Describe uncertainty from small synthetic samples.
