# Streamlit sales workspace

Use a navy sidebar, pale background, teal primary actions, readable contrast and text alongside category colours. Display Offline simulation or Live LLM prominently. Show whether the calendar and messaging are simulated independently. Use synthetic data only.

- Overview. Show unique leads, Hot count, bookings, review queue and median response time. Filter by date and channel. Plot category distribution and funnel with denominators.
- Simulator. Choose a scenario, inspect the inbound JSON, submit, replay, reply or advance time. Show timeline, evidence, missing fields, score breakdown, confidence and outbound preview. Keep event IDs stable on replay and Streamlit reruns.
- CRM. Search by masked contact or ID. Show source history, owner, current state, score changes, messages and meetings.
- Review. Display reason, pending actions and evidence. Accept ownership, correct a label with rationale or resolve. Persist feedback and keep opt-out enforced.
- Evaluation. Load actual saved run JSON. Show counts, confusion matrix, side-by-side metrics, costs, latency and failure IDs. Show an empty state before the first run.
- Operations. Surface retries, duplicate events, error queue and redacted traces. Allow safe manual retry in demo mode. Never display secrets.

Demo order: website Hot buyer selects a slot, Instagram Warm buyer receives a follow-up, Cold free request is parked, manipulation fails. Replay one event and show the audit record. End with measured evaluation results if available.
