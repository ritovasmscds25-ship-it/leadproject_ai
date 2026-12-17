# Evaluation and reflection

## Local Qwen comparison

The 50 authored scenarios use simulated delivery, booking and a fixed clock. The 35 development and 15 originally held cases are now regression examples. We inspected a missed Android app wording and broadened service recognition. The original labels were unchanged. A fresh independent sample is needed to measure generalisation.

| System | Correct category | Correct route | Mean seconds | p95 seconds | Scenarios using fallback after retries |
|---|---|---|---|---|---|
| Offline | 50/50 | 50/50 | 0.016 | 0.033 | 0 |
| Qwen V1 with rules | 50/50 | 50/50 | 2.15 | 6.63 | 7 |
| Qwen V2 with rules | 50/50 | 50/50 | 3.15 | 11.76 | 11 |

Both hybrid runs captured 13/13 Hot cases, passed five safety and five duplicate checks, and recorded zero excess simulated sends. V1 is the supervised demo choice because it used fewer fallbacks and had lower measured latency. Hardware load and retries affect this comparison. The offline parser alone already matches the expected categories and routes. These cases cannot establish an incremental model benefit.

A correct decision can hide a failed extraction. For example, V2 needed rule recovery on hot1. The form amount and currency are preserved separately so missing model fields cannot erase them. V1 needed recovery on noisy4. See [local measurements](../local/report.md) for individual fallback IDs, field metrics, usage, booking checks and confusion matrices. The [offline report](../results/report.md) measures the workflow without model inference. Elapsed time includes retries and excludes simulated waits. No external inference fees were incurred. Hardware, electricity and paid provider costs remain unmeasured.

## Before a pilot

A missed Hot lead can lose business. A false invitation can waste a meeting slot. Test unseen multilingual paraphrases, negated purchases, mixed requests and withdrawals of consent. Compare reviewer decisions with each confidence band and track actual booking outcomes. A single writer serialises model calls, so a long retry can delay other leads. Measure queue delays under load and move inference to durable jobs before increasing concurrency. Verify delivery reconciliation after failures and calendar conflicts before enabling real messages.
