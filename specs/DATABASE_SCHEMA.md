# Relational design

Use UUID primary keys, UTC timestamps and migrations. SQLAlchemy initializes SQLite tables at startup. Use foreign keys for all lead references.

| Table | Columns and constraints |
|---|---|
| leads | id, source, name, email, phone, company, location, need, budget, currency, timeline_days, authority, score 0–100, category, reason, confidence 0–1, status, owner, opted_out, version, created_at, updated_at |
| identities | lead_id, kind, normalized_value, verified. Unique confirmed identity per kind and value |
| events | source, event_id, lead_id, received_at, state, redacted_input. Unique source plus event_id |
| messages | lead_id, thread_id, event_id, direction, channel, body, sent_at, delivery_state |
| assessments | lead_id, event_id, evidence, extracted_fields, points, category, confidence, rubric_version, reason, created_at |
| activities | lead_id, event_id, masked_input, masked_output, model, prompt_version, decision, action, timestamp |
| outbox | lead_id, unique action_key, type, payload, due_at, attempts, status, provider_id |
| meetings | lead_id, calendar_id, slot_utc, timezone, unique request_key, provider_id, status. Reserve each active calendar slot once |
| reviews | lead_id, reason, owner, summary, disposition, corrected_label, opened_at, resolved_at |
| errors | event_id, stage, attempt, masked_error, retry_at, resolved_at |

Match verified email or phone and channel IDs. Never merge on name alone. Route contradictory identities for review. Insert event atomically under a unique key. Lock or version-check lead updates. Save lead, history and pending action in one transaction. A worker claims actions atomically, checks suppression and rate limits, then delivers. Reuse provider keys and reconcile uncertain results before retrying. If intake cannot persist, return a retryable response. Keep failed work durable across restarts.
