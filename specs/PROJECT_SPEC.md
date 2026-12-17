# Product and workflow

A small technology-services sales team needs to identify serious buyers quickly. Assume websites, mobile apps, analytics, AI chatbots and workflow automation are in scope. A salesperson owns escalations. A manager reviews outcomes. All pricing thresholds are internal assumptions, never quotes.

1. Accept Instagram DM and website form events. Preserve source, event ID, timestamp, channel identity, message and available contact fields. Validate payloads and normalise identifiers. Associate replies with an existing thread.
2. Before model calls, process opt-outs, complaints, abuse, legal threats and human requests. Suppress all outreach on opt-out. If a complaint also requests opt-out, create an internal handover while maintaining suppression.
3. Extract need, budget with currency, timeline, authority, company, location and contact details with evidence. Preserve unknowns. Ask at most two targeted questions per cycle in one message. Prefer unclear need, budget or timeline. A reply updates known facts. After 24 hours without a reply, score conservatively and check confidence. Provide a fast-forward button.
4. Store score, explanation and evidence for every lead. For urgent safety cases, route immediately and record a provisional assessment from available evidence without delaying escalation. Keep sales category separate from routing status.
5. Hot leads enter a Google Meet consultation dialogue. Ask permission, retrieve calendar slots, display timezone, accept selection, recheck availability and confirm only after successful creation. Label simulated slots and confirmations. Warm leads receive one approved personalised follow-up. Park Cold leads. Low confidence goes to a named review queue.
6. Limit automated messages to three per rolling 24 hours per lead across channels, including clarification and booking. Combine the invitation and available slots where helpful. Defer excess messages and recheck consent before dispatch. Pause outreach during review.

Document why the simulator avoids external approvals and makes tests reproducible. Use environment variables for all secrets. Mask personal data in audit views and traces.
