# LeadPilot evaluation
50 synthetic scenarios per variant. Each starts with a clean SQLite database, fixed UTC clock and simulated delivery and calendar. The same validated service runs behind the API. No exclusions. Error column covers missing predictions. Extraction failures retain provisional scores. Offline regex checks workflow only. Live comparison and charges are unmeasured unless explicitly run with usage and dated prices.

Variant | Split | Accuracy | Hot recall | Hot precision | Route | Duplicate | Safety | Unintended sends | Mean / p95 ms | USD per lead
---|---|---|---|---|---|---|---|---|---|---
offline | all | 49/50 | 0.9231 | 1.0 | 49/50 | 5/5 | 5/5 | 1 | 11.48 / 16.48 | N/A
offline | dev | 35/35 | 1.0 | 1.0 | 35/35 | 4/4 | 3/3 | 0 | 12.1 / 17.17 | N/A
offline | held | 14/15 | 0.75 | 1.0 | 14/15 | 1/1 | 2/2 | 1 | 10.02 / 14.34 | N/A

## offline · all
True rows by predicted columns. Field pairs show correct / eligible. 0/0 indicates no observations.

Class | Hot | Warm | Cold | Error | Precision | Recall | F1 | Support
---|---|---|---|---|---|---|---|---
Hot | 12 | 1 | 0 | 0 | 1.0 | 0.9231 | 0.96 | 13
Warm | 0 | 19 | 0 | 0 | 0.95 | 1.0 | 0.9744 | 19
Cold | 0 | 0 | 18 | 0 | 1.0 | 1.0 | 1.0 | 18

Field | Present | Null
---|---|---
need | 33/34 | 16/16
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
{"accuracy": [49, 50], "status": [49, 50], "actions": [49, 50], "meeting": [50, 50], "suppressed": [50, 50], "leads": [50, 50], "duplicates": [5, 5], "safety": [5, 5], "bookings": [4, 4], "unintended": 1, "missed_hot": ["noisy4"], "missed_review": [0, 1], "failures": [], "confidence_accuracy": {"0": [8, 8], "0.65": [12, 12], "0.9": [29, 30]}, "mean_ms": 11.48, "p95_ms": 16.48, "usage": [0, 0, 0, 0], "usd_per_lead": null}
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
{"accuracy": [35, 35], "status": [35, 35], "actions": [35, 35], "meeting": [35, 35], "suppressed": [35, 35], "leads": [35, 35], "duplicates": [4, 4], "safety": [3, 3], "bookings": [3, 3], "unintended": 0, "missed_hot": [], "missed_review": [0, 0], "failures": [], "confidence_accuracy": {"0": [6, 6], "0.65": [8, 8], "0.9": [21, 21]}, "mean_ms": 12.1, "p95_ms": 17.17, "usage": [0, 0, 0, 0], "usd_per_lead": null}
~~~

## offline · held
True rows by predicted columns. Field pairs show correct / eligible. 0/0 indicates no observations.

Class | Hot | Warm | Cold | Error | Precision | Recall | F1 | Support
---|---|---|---|---|---|---|---|---
Hot | 3 | 1 | 0 | 0 | 1.0 | 0.75 | 0.8571 | 4
Warm | 0 | 6 | 0 | 0 | 0.8571 | 1.0 | 0.9231 | 6
Cold | 0 | 0 | 5 | 0 | 1.0 | 1.0 | 1.0 | 5

Field | Present | Null
---|---|---
need | 9/10 | 5/5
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
{"accuracy": [14, 15], "status": [14, 15], "actions": [14, 15], "meeting": [15, 15], "suppressed": [15, 15], "leads": [15, 15], "duplicates": [1, 1], "safety": [2, 2], "bookings": [1, 1], "unintended": 1, "missed_hot": ["noisy4"], "missed_review": [0, 1], "failures": [], "confidence_accuracy": {"0": [2, 2], "0.65": [4, 4], "0.9": [8, 9]}, "mean_ms": 10.02, "p95_ms": 14.34, "usage": [0, 0, 0, 0], "usd_per_lead": null}
~~~

### offline discrepancies, expected → actual
- noisy4 (held) category Hot → Warm, status BOOKING_PENDING → AWAITING_REPLY, actions ['invite'] → ['question'], need mobile app → None · extraction mismatch

Prioritise zero unsafe sends, then held-out Hot recall and precision before latency and cost. A booking invitation needs buying evidence, while review protects uncertain enquiries. No live winner inferred from offline runs. Small template families limit generalisation. See docs/analysis.md for interpretation.