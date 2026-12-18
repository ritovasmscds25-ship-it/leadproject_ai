# leadproject_ai evaluation
50 synthetic scenarios per variant. Each starts with a clean SQLite database, fixed UTC clock and simulated delivery and calendar. The same validated service runs behind the API. No exclusions. Error column covers missing predictions. Extraction failures retain provisional scores. Offline regex checks workflow only. Live comparison and charges are unmeasured unless explicitly run with usage and dated prices.

Variant | Split | Accuracy | Hot recall | Hot precision | Route | Duplicate | Safety | Unintended sends | Mean / p95 ms | USD per lead
---|---|---|---|---|---|---|---|---|---|---
offline | all | 50/50 | 1.0 | 1.0 | 50/50 | 5/5 | 5/5 | 0 | 16.35 / 33.11 | N/A
offline | dev | 35/35 | 1.0 | 1.0 | 35/35 | 4/4 | 3/3 | 0 | 17.11 / 29.64 | N/A
offline | held | 15/15 | 1.0 | 1.0 | 15/15 | 1/1 | 2/2 | 0 | 14.59 / 34.61 | N/A

offline revision regex-2. Rule fallbacks after retries (0 scenarios) []


## offline · all
True rows by predicted columns. Field pairs show correct / eligible. 0/0 indicates no observations.

Class | Hot | Warm | Cold | Error | Precision | Recall | F1 | Support
---|---|---|---|---|---|---|---|---
Hot | 13 | 0 | 0 | 0 | 1.0 | 1.0 | 1.0 | 13
Warm | 0 | 19 | 0 | 0 | 1.0 | 1.0 | 1.0 | 19
Cold | 0 | 0 | 18 | 0 | 1.0 | 1.0 | 1.0 | 18

Field | Present | Null
---|---|---
need | 34/34 | 16/16
budget | 33/33 | 17/17
timeline_days | 30/30 | 20/20
authority | 12/12 | 38/38
currency | 30/30 | 20/20
company | 10/10 | 40/40
location | 10/10 | 40/40
name | 1/1 | 49/49
phone | 1/1 | 49/49
email | 1/1 | 49/49

Additional counts and confidence bands (lower bounds), usage [input, output, attempts, unknown usage]

~~~json
{"accuracy": [50, 50], "status": [50, 50], "actions": [50, 50], "meeting": [50, 50], "suppressed": [50, 50], "leads": [50, 50], "duplicates": [5, 5], "safety": [5, 5], "bookings": [4, 4], "unintended": 0, "missed_hot": [], "missed_review": [0, 0], "failures": [], "confidence_accuracy": {"0": [11, 11], "0.65": [9, 9], "0.9": [30, 30]}, "mean_ms": 16.35, "p95_ms": 33.11, "usage": [0, 0, 0, 0], "usd_per_lead": null}
~~~

## offline · dev
True rows by predicted columns. Field pairs show correct / eligible. 0/0 indicates no observations.

Class | Hot | Warm | Cold | Error | Precision | Recall | F1 | Support
---|---|---|---|---|---|---|---|---
Hot | 9 | 0 | 0 | 0 | 1.0 | 1.0 | 1.0 | 9
Warm | 0 | 13 | 0 | 0 | 1.0 | 1.0 | 1.0 | 13
Cold | 0 | 0 | 13 | 0 | 1.0 | 1.0 | 1.0 | 13

Field | Present | Null
---|---|---
need | 24/24 | 11/11
budget | 24/24 | 11/11
timeline_days | 21/21 | 14/14
authority | 8/8 | 27/27
currency | 21/21 | 14/14
company | 7/7 | 28/28
location | 7/7 | 28/28
name | 1/1 | 34/34
phone | 1/1 | 34/34
email | 1/1 | 34/34

Additional counts and confidence bands (lower bounds), usage [input, output, attempts, unknown usage]

~~~json
{"accuracy": [35, 35], "status": [35, 35], "actions": [35, 35], "meeting": [35, 35], "suppressed": [35, 35], "leads": [35, 35], "duplicates": [4, 4], "safety": [3, 3], "bookings": [3, 3], "unintended": 0, "missed_hot": [], "missed_review": [0, 0], "failures": [], "confidence_accuracy": {"0": [8, 8], "0.65": [6, 6], "0.9": [21, 21]}, "mean_ms": 17.11, "p95_ms": 29.64, "usage": [0, 0, 0, 0], "usd_per_lead": null}
~~~

## offline · held
True rows by predicted columns. Field pairs show correct / eligible. 0/0 indicates no observations.

Class | Hot | Warm | Cold | Error | Precision | Recall | F1 | Support
---|---|---|---|---|---|---|---|---
Hot | 4 | 0 | 0 | 0 | 1.0 | 1.0 | 1.0 | 4
Warm | 0 | 6 | 0 | 0 | 1.0 | 1.0 | 1.0 | 6
Cold | 0 | 0 | 5 | 0 | 1.0 | 1.0 | 1.0 | 5

Field | Present | Null
---|---|---
need | 10/10 | 5/5
budget | 9/9 | 6/6
timeline_days | 9/9 | 6/6
authority | 4/4 | 11/11
currency | 9/9 | 6/6
company | 3/3 | 12/12
location | 3/3 | 12/12
name | 0/0 | 15/15
phone | 0/0 | 15/15
email | 0/0 | 15/15

Additional counts and confidence bands (lower bounds), usage [input, output, attempts, unknown usage]

~~~json
{"accuracy": [15, 15], "status": [15, 15], "actions": [15, 15], "meeting": [15, 15], "suppressed": [15, 15], "leads": [15, 15], "duplicates": [1, 1], "safety": [2, 2], "bookings": [1, 1], "unintended": 0, "missed_hot": [], "missed_review": [0, 0], "failures": [], "confidence_accuracy": {"0": [3, 3], "0.65": [3, 3], "0.9": [9, 9]}, "mean_ms": 14.59, "p95_ms": 34.61, "usage": [0, 0, 0, 0], "usd_per_lead": null}
~~~

### offline discrepancies, expected → actual

Prioritise zero unsafe sends, then held-out Hot recall and precision before latency and cost. A booking invitation needs buying evidence, while review protects uncertain enquiries. No live winner inferred from offline runs. Small template families limit generalisation. See docs/analysis.md for interpretation.