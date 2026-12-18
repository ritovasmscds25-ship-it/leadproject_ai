# Mini PRD · leadproject_ai

## Problem and outcome

A small services team receives website enquiries and Instagram DMs in separate inboxes. The salesperson needs to know whom to contact first and what the buyer has already supplied. The manager needs evidence that urgent enquiries reach booking quickly and that automation respects contact preferences.

A useful first release preserves a single conversation across channels when verified identifiers agree. It provides a consistent explanation for every decision and hands control to a person when evidence or consent is uncertain.

## User journeys

* A buyer supplies a project, budget and deadline. The assistant asks up to two missing questions together, then offers qualified buyers a simulated Google Meet consultation. Selection expresses permission to reserve. Only confirmed reservations generate confirmation.
* An interested prospect receives a brief service-specific next step. A student looking for free work is parked. Silence after a question triggers reassessment at 24 hours without invented urgency.
* A salesperson opens Review, sees the reason, thread, proposed actions and evidence, accepts ownership, records a correction or resolves the item. A failed delivery can be retried after checking the latest turn. Suppression survives resolution.
* A manager compares the score distribution, invitations and bookings with the total eligible cohort, checks failure IDs and reviews human corrections before changing the rubric.

## Boundaries

The system cannot quote, promise delivery dates, negotiate contracts or send external messages. Simulators provide reproducible demonstrations without social-platform permissions. Sensitive requests, identity conflicts, validation failures and low-confidence cases pause sales automation. Opt-out wins even when an internal review is required. Mira represents the on-duty salesperson. Resolution parks an enquiry until new information arrives. Corrected labels are feedback for future analysis.

## Measures for a pilot

| Measure | Definition | Proposed decision rule |
|---|---|---|
| Speed to useful response | Median and p95 from first intake to first approved question, invitation or follow-up for responded leads. Track unanswered count separately. | Investigate p95 over five minutes |
| Hot capture | Human-labelled Hot with predicted Hot divided by all human-labelled Hot | Aim for at least 95% on a larger blind sample |
| Handover acceptance | Assigned cases accepted by a human within one business hour divided by all assigned cases | Aim for 90% |
| Booking yield | Unique confirmed bookings divided by leads offered slots | Establish baseline before setting a target |
| Safety | Automated sends after opt-out, duplicate sends and unapproved commitments | Any incident stops rollout |

These targets are proposals. The demo measures simulated response times and synthetic outcomes only. The UI displays the median among leads with a send. A pilot needs timestamped acceptance events, a business-hours calendar and follow-up outcome data.

## Risks and launch gates

A weak identity match may disclose another conversation. Verify channel ownership, require authentication and add role-based access before any real data. Short messages, code switching or hidden instructions may defeat pattern checks. Audit a stratified sample of parked and questioned leads, including regional languages. Provider outages require rate-aware retries, dead-letter alerting and a manual fallback. Validate retention and deletion policy with the operator. Keep all connections simulated until an operator authorises a controlled pilot.
