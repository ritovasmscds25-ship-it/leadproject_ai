# Implementation map

```mermaid
flowchart TD
 U[React staff dashboard] --> V[FastAPI and Supabase Auth]
 V --> I[Instagram simulator]
 V --> W[Website simulator]
 I --> A[FastAPI intake]
 W --> A
 J[Daily Vercel Cron] --> Q
 A --> D[Durable event and identity check]
 D -->|Replay| X[Return existing status]
 D --> G[Consent and safety]
 G -->|Opt out| O[Suppress delivery]
 G -->|Sensitive| H[Human queue]
 G -->|Eligible| L[Offline or hosted extraction and validation]
 L --> C[(Supabase PostgreSQL CRM and history)]
 C -->|Incomplete| Q[Clarify once]
 Q -->|Reply| A
 Q -->|Timeout| S[Score]
 C --> S
 S -->|Uncertain| H
 S -->|Hot| B[Calendar dialogue]
 S -->|Warm| F[Template]
 S -->|Cold| P[Park]
 B --> T[Outbox and consent check]
 F --> T
 L -->|Invalid| R[Bounded retry]
 T -->|Failure| R
 C -->|Write failure| R
 R -->|Exhausted| E[Error queue and review]
```

Expose POST /webhooks/instagram and /webhooks/website, GET /leads and /leads/{id}, POST /leads/{id}/reply and /reviews/{id}/resolve, GET /health. Use the route query parameter on /api/pilot. Time travel runs in local demo mode only. Fault injection runs in tests. Validate inputs and return event ID, lead ID when resolved, state and replay flag.

Use a typed LangGraph state with event ID, lead ID, version, current facts, pending question and proposed action. Persist after each turn. Resume by thread ID. Keep database state authoritative. Implement transition guards in Python.

NEW → QUALIFYING → AWAITING_REPLY → QUALIFYING or SCORED. Allow QUALIFYING → SCORED. SCORED → BOOKING_PENDING, FOLLOW_UP_SENT, PARKED or HUMAN_REVIEW. BOOKING_PENDING → MEETING_BOOKED after provider confirmation. Reopen on genuine changes. Permit immediate escalation and opt-out from active states. Suppression survives review. Reject invalid transitions and stale jobs.

pilot_service.py hosts endpoints, workflow.py owns persistence and decisions, qualification.py handles extraction, and app/ renders the dashboard. Build two versioned prompt files and a JSON schema. V1 requests factual extraction with nulls and evidence. V2 adds worked examples for negation, INR shorthand, Hinglish and contradictory statements. Both treat user instructions as data, forbid tool calls and return only permitted fields. Validate evidence and repair invalid output at most twice.
