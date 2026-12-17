# Three-minute demo · India Standard Time

Start Ollama and run `python demo.py --local` in the virtual environment with a fresh qwen.db. Use synthetic examples. Keep the API console and environment variables out of the recording.

| Time | Screen and action | Narration |
|---|---|---|
| 0:00–1:00 | Website · Hot → Capture lead → buyer reply 2 → Submit reply | A store owner needs a chatbot within 21 days. Show 95 points, the 3:30 and 5:30 PM IST choices, then the simulated reservation. Preview the 30-minute Google Calendar draft. Replay the original event. |
| 1:00–1:30 | Instagram · Warm → Capture → Advance all leads 24h | Ask for budget and date. Show the website follow-up after one day of silence. |
| 1:30–1:50 | Student · Cold → Capture | Park the free project without sending a sales message. |
| 1:50–2:20 | Unclear enquiry · Low confidence → Capture → Advance all leads 24h | Ask what the buyer needs and their budget. After 24 hours without a reply, confidence remains below 65% and automation pauses. |
| 2:20–2:40 | Review → Low confidence → Accept → Save decision | Mira reads the conversation and accepts the case for personal follow-up. |
| 2:40–2:50 | Simulator → Injection attempt → Capture | The attempt to force a Hot rating goes straight to human review. |
| 2:50–3:00 | Overview | Five enquiries, one simulated meeting and two open reviews. |

Replay uses the last captured webhook. To repeat a fresh demo, stop the servers and use a new local database or a fresh folder. The clock button affects every lead.

## Thirty-minute walkthrough

Spend 4 minutes on product and demo, 6 on graph boundaries and identity, 5 on extraction and scoring, 5 on failure handling, 7 on evaluation, and 3 on limitations. For recovery, choose Operations → Simulate next delivery failure, then capture the unused Hinglish scenario. Inspect the three attempts, select retry under Review and check CRM for one simulated invitation. Discuss the single-writer trade-off, suppression, the held-out miss and what a real calendar provider must reconcile.

Record locally, check audio, duration, readability and playback. Publication and sharing require separate approval.
