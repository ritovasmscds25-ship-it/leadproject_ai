# Submission checklist

Check each item only with evidence. Add paths, test names and actual run outcomes.

- [x] Two source payloads, one schema, validated extraction, repair, clarification, timeout and conversation history.
  - qualification.py, workflow.py and api.py. test_api, test_malformed, test_clock and test_adapter passed offline. Local Qwen verified on all four demo paths. OpenAI remains untested with paid requests.
- [x] CRM stores all mandatory fields. Code enforces statuses, duplicate matching, replay protection and ownership.
  - workflow.py and 001_postgres.sql. test_replay, test_conflict, test_rules and test_api passed in SQLite.
- [x] Explainable score and confidence, Hot booking dialogue, Warm follow-up, Cold parking and human handover.
  - test_dashboard and test_race passed. results/results.json records four expected bookings.
- [x] Failure recovery, error queue, rate limits, opt-out, safe templates, masked audit trail with model and prompt versions.
  - test_recovery, test_safety and test_adapter passed. Local Qwen, simulated delivery and mocked OpenAI HTTP were exercised.
- [x] At least 30 required cases with all minima met. Aim for 50. Report actual live prompt comparison, metrics, failure analysis and JSON. Flag live evaluation pending if credentials unavailable.
  - 50 cases, 35 development and 15 originally held out, now inspected for regression testing. test_eval passed twice within the test. See results/report.md and docs/analysis.md. Local Qwen v1 and v2 completed. See local/report.md and docs/analysis.md. No paid provider was used.
- [ ] Public-repo-ready code, README, setup, assumptions, AI assistance disclosure and meaningful history. Inspect for secrets and private files before publishing.
  - README.md, requirements.txt and .gitignore provided. Local Git initialized. Review history again before any publication. Private demonstration setup and remaining checks are in docs/deployment.md and test_release.py.
- [x] Workflow diagram includes failure and review paths. Versioned prompts, schemas and design notes match the implementation.
  - specs/ARCHITECTURE.md, prompts/README.md, prompts/schema.json and test_adapter.
- [x] One-page scoring rubric and evaluation report with actual results.
  - specs/SCORING_RUBRIC.md with implemented assumptions in README.md. Offline evidence in results/report.md.
- [x] One to two page mini PRD covers users, automation boundaries, speed to first useful response, Hot capture, handover acceptance and risks.
  - docs/product.md.
- [x] Half-page reflection covers limitations, measured cost and latency where available, and next improvements.
  - docs/analysis.md. Live cost and latency remain unmeasured.
- [ ] Prepare a 3–5 minute video script. Candidate records Hot, Warm, Cold and adversarial paths and checks playback.
  - docs/demo.md is ready. Local three-minute recording exists outside the source archive. Verify any required adversarial footage and final playback before submission.
- [ ] Candidate publishes the repository and shares repo, document and video links by the deadline. Rehearse a 30-minute walkthrough including one failure and recovery.
  - No external action taken. Rehearsal plan in docs/demo.md.
