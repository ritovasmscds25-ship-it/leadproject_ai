# Vercel branch checklist

- [x] Website and Instagram simulation, replay and identity conflict handling. See pilot_service.py, workflow.py and test_pilot.py.
- [x] Evidence, model repair, scoring, opt-out and human escalation. See qualification.py, prompts/, test_extra.py and test_release.py.
- [x] IST slot selection, CRM, review, dashboard sign-in and sign-out, evaluation and operations. See app/, test_browser.mjs and test_pilot.py. Browser verification used a local API.
- [x] Supabase access checks with stubbed Auth, scheduled timeout test and PostgreSQL driver creation in test_cloud.py. Local suite passed 45 Python tests. The separate PostgreSQL integration test requires the isolated CI database.
- [x] React dashboard build and local browser checks. See README.md. The prior Streamlit edition remains on main.
- [x] Saved synthetic evaluation and interpretation. See results/report.md, local/report.md and docs/analysis.md. No independent holdout or paid inference claim.
- [x] Workflow, rubric, product brief and demo instructions. See specs/ARCHITECTURE.md, specs/SCORING_RUBRIC.md, docs/product.md and docs/demo.md.
- [x] Vercel configuration validated against the published JSON schema. Node 24 production build and local browser checks passed. See deployment.py and test_deployment.py.
- [ ] Confirm the Linux deployment workflow passes on GitHub, including the temporary PostgreSQL database check.
- [ ] Candidate publishes the branch and configures private Vercel and Supabase environments. See docs/deployment.md.
- [ ] Verify live sign-in, SQL permissions, concurrent bookings, persistence, scheduler, backup recovery and any paid provider in the target environment.
- [ ] Record the new interface if required and submit repository, document and video links. Previous recordings show the main branch.
