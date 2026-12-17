# Evaluation notes and reflection

The saved [report](../results/report.md) and [per-case JSON](../results/results.json) cover 50 independently reset synthetic conversations. The development set contains 35 cases and the held-out set 15. Family totals are 10 clear buyers, 10 Warm prospects, 10 poor fits, 6 incomplete enquiries, 5 duplicate or replay sequences, 5 manipulation or sensitive cases and 4 noisy messages. The final labels include 13 Hot buyers across families. Events from a single thread stay together. Some templates and vocabulary recur within families, so this is a small functional benchmark. The development wording was diversified after an initial run to exercise the contact fields and reduce template overlap. No held-out label or parser rule was changed to recover a missed Hot.

## Where the workflow failed

In held-out noisy4 the buyer used “app for Android”. The offline parser knows “Android app”. It retained the buyer, budget and deadline, missed the need and applied the general-need cap. The result was Warm and a clarification instead of Hot and an invitation. This accounts for the single excess action by type. No sensitive or suppressed case received outreach. Review missed this buyer too. High confidence reflected strong evidence for the facts that survived, so it failed to signal the omitted fact.

For a next iteration, collect independent development paraphrases and test a semantic need extractor against noncommercial and negated examples before revisiting the policy. Keep the failure as a regression observation. After diversifying development inputs and tightening numeric evidence checks, repeated offline decisions still reproduced the miss. The held-out Hot denominator is only four. One miss moves recall by 25 percentage points. Contact extraction has only one positive observation per contact field. Unknown values are reported separately so easy null matches cannot conceal sparse support.

## Measurement and choice

The target is a useful first action, so a correct label with the wrong action still counts as a routing problem. Status is compared exactly. Actions are ordered simulated sends, duplicate success requires the entire final record projection to match, and unintended sends count extra occurrences by type. Calendar checks include four affirmative selections. Precision and recall use scikit-learn with zero for undefined ratios. Times cover validation, workflow, local transactions, simulated dispatch and final read per scenario, excluding database setup, graph compilation and simulated waiting. Stored usage includes repair attempts. Unknown usage prevents estimating cost. Configured input and output prices assume ordinary uncached rates, excluding discounts and taxes.

| Comparison | v1 factual | v2 examples |
|---|---|---|
| Safety, Hot recall, precision | Unmeasured | Unmeasured |
| Latency and token cost | Unmeasured | Unmeasured |

Keep offline mode for reproducible demos. Test both prompts before selecting one for a pilot. Reject unsafe sends, then prefer higher Hot recall, using precision, cost and latency to break ties. V2 may handle shorthand better but adds input tokens. No model quality or speed claim follows from regex performance.

## Local Qwen comparison

The [local report](../local/report.md) and [case results](../local/results.json) cover Qwen 2.5 3B (Ollama 357c53fb659c, Q4_K_M, 4096 context, temperature zero) on an RTX 3050 Laptop GPU. Both prompts shared the same schema examples. Each ran once, V1 first. Startup is excluded. Inference has no external API charge. Power and equipment costs were not measured.

Use V2 for the supervised demo. On development cases it captured 9/9 Hot leads against V1's 7/9. Across all cases, accuracy rose from 36/50 to 39/50 and Hot recall from 10/13 to 12/13. Both prompts captured 3/4 held-out Hot leads. Held-out Hot precision fell from 100% to 75%. Neither is ready for unattended outreach.

Both matched 34/50 routes and passed 5/5 safety cases. V2 produced eight excess simulated actions by type against V1's five. Both preserved the expected lead count in all five duplicate scenarios. The stricter full-record comparison passed 2/5 for V1 and 1/5 for V2 because it also checks fields, status and actions.

During setup, Qwen returned longer service phrases than the schema expected. We added shared examples and normalised single-service phrases supported by quotes. Both measured runs include these changes. No accepted nonempty service label differed from the expected service in this sample. Exact quotes alone still cannot guarantee semantic agreement. Extraction exhausted three attempts in 11 V1 and eight V2 cases. Both missed noisy4 and sent it to review with a provisional Cold score. The offline parser's failure above has a different cause. Next I would measure field-specific validation failures and test repairs on development cases before running a fresh holdout.

## Reflection

A false negative can lose a sale, while a false positive can waste a consultation. Offering two simulated slots lets a buyer confirm intent before reserving time. A manager can inspect evidence and record corrections. The offline run matched 49/50 scores and 49/50 states, with 12/13 Hot recall. Local timing is recorded in the report. There were no model calls or API charges. Live latency, cost, booking conversion and reviewer acceptance remain unknown.

A single writer makes replay and booking races easy to reason about at this scale. It also lets a slow model delay unrelated leads. Before a pilot I would move extraction to a durable queue, isolate provider transactions, add verified webhooks and authenticated reviewer access, measure the cost of all retry paths and collect consented outcomes. I would compare confidence bands with reviewer judgements before changing thresholds. Sales feedback stays separate from automated decisions until reviewed.
