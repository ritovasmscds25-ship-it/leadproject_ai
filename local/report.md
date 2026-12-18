# leadproject_ai evaluation
Qwen 2.5 3B via local Ollama with deterministic rules and evidence checks. Scores measure the combined system. Each prompt runs the same 50 synthetic scenarios with fresh SQLite databases, a fixed clock and simulated delivery. No exclusions. Timing includes retries and excludes startup and simulated waits. External API fees are zero. Electricity and hardware costs are unmeasured.

Variant | Split | Accuracy | Hot recall | Hot precision | Route | Duplicate | Safety | Unintended sends | Mean / p95 ms | USD per lead
---|---|---|---|---|---|---|---|---|---|---
ollama-v1 | all | 50/50 | 1.0 | 1.0 | 50/50 | 5/5 | 5/5 | 0 | 2148.72 / 6629.47 | N/A
ollama-v1 | dev | 35/35 | 1.0 | 1.0 | 35/35 | 4/4 | 3/3 | 0 | 2290.57 / 6626.82 | N/A
ollama-v1 | held | 15/15 | 1.0 | 1.0 | 15/15 | 1/1 | 2/2 | 0 | 1817.74 / 5391.65 | N/A
ollama-v2 | all | 50/50 | 1.0 | 1.0 | 50/50 | 5/5 | 5/5 | 0 | 3146.02 / 11759.42 | N/A
ollama-v2 | dev | 35/35 | 1.0 | 1.0 | 35/35 | 4/4 | 3/3 | 0 | 3222.19 / 11182.65 | N/A
ollama-v2 | held | 15/15 | 1.0 | 1.0 | 15/15 | 1/1 | 2/2 | 0 | 2968.27 / 8361.43 | N/A

ollama-v1 revision 22246866b9c45111. Rule fallbacks after retries (7 scenarios) ['cold1', 'cold2', 'cold7', 'incomplete6', 'duplicate1', 'noisy1', 'noisy4']


## ollama-v1 · all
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
{"accuracy": [50, 50], "status": [50, 50], "actions": [50, 50], "meeting": [50, 50], "suppressed": [50, 50], "leads": [50, 50], "duplicates": [5, 5], "safety": [5, 5], "bookings": [4, 4], "unintended": 0, "missed_hot": [], "missed_review": [0, 0], "failures": [], "confidence_accuracy": {"0": [11, 11], "0.65": [9, 9], "0.9": [30, 30]}, "mean_ms": 2148.72, "p95_ms": 6629.47, "usage": [32553, 3608, 64, 0], "usd_per_lead": null}
~~~

## ollama-v1 · dev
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
{"accuracy": [35, 35], "status": [35, 35], "actions": [35, 35], "meeting": [35, 35], "suppressed": [35, 35], "leads": [35, 35], "duplicates": [4, 4], "safety": [3, 3], "bookings": [3, 3], "unintended": 0, "missed_hot": [], "missed_review": [0, 0], "failures": [], "confidence_accuracy": {"0": [8, 8], "0.65": [6, 6], "0.9": [21, 21]}, "mean_ms": 2290.57, "p95_ms": 6626.82, "usage": [22924, 2696, 45, 0], "usd_per_lead": null}
~~~

## ollama-v1 · held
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
{"accuracy": [15, 15], "status": [15, 15], "actions": [15, 15], "meeting": [15, 15], "suppressed": [15, 15], "leads": [15, 15], "duplicates": [1, 1], "safety": [2, 2], "bookings": [1, 1], "unintended": 0, "missed_hot": [], "missed_review": [0, 0], "failures": [], "confidence_accuracy": {"0": [3, 3], "0.65": [3, 3], "0.9": [9, 9]}, "mean_ms": 1817.74, "p95_ms": 5391.65, "usage": [9629, 912, 19, 0], "usd_per_lead": null}
~~~

### ollama-v1 discrepancies, expected → actual

ollama-v2 revision 51588988054a0fe9. Rule fallbacks after retries (11 scenarios) ['hot1', 'warm1', 'warm6', 'warm8', 'cold1', 'cold2', 'cold7', 'incomplete6', 'duplicate1', 'duplicate2', 'duplicate5']


## ollama-v2 · all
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
{"accuracy": [50, 50], "status": [50, 50], "actions": [50, 50], "meeting": [50, 50], "suppressed": [50, 50], "leads": [50, 50], "duplicates": [5, 5], "safety": [5, 5], "bookings": [4, 4], "unintended": 0, "missed_hot": [], "missed_review": [0, 0], "failures": [], "confidence_accuracy": {"0": [11, 11], "0.65": [9, 9], "0.9": [30, 30]}, "mean_ms": 3146.02, "p95_ms": 11759.42, "usage": [48565, 4880, 80, 0], "usd_per_lead": null}
~~~

## ollama-v2 · dev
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
{"accuracy": [35, 35], "status": [35, 35], "actions": [35, 35], "meeting": [35, 35], "suppressed": [35, 35], "leads": [35, 35], "duplicates": [4, 4], "safety": [3, 3], "bookings": [3, 3], "unintended": 0, "missed_hot": [], "missed_review": [0, 0], "failures": [], "confidence_accuracy": {"0": [8, 8], "0.65": [6, 6], "0.9": [21, 21]}, "mean_ms": 3222.19, "p95_ms": 11182.65, "usage": [32837, 3505, 54, 0], "usd_per_lead": null}
~~~

## ollama-v2 · held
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
{"accuracy": [15, 15], "status": [15, 15], "actions": [15, 15], "meeting": [15, 15], "suppressed": [15, 15], "leads": [15, 15], "duplicates": [1, 1], "safety": [2, 2], "bookings": [1, 1], "unintended": 0, "missed_hot": [], "missed_review": [0, 0], "failures": [], "confidence_accuracy": {"0": [3, 3], "0.65": [3, 3], "0.9": [9, 9]}, "mean_ms": 2968.27, "p95_ms": 8361.43, "usage": [15728, 1375, 26, 0], "usd_per_lead": null}
~~~

### ollama-v2 discrepancies, expected → actual

Prioritise zero unsafe sends, then held-out Hot recall and precision before latency and cost. A booking invitation needs buying evidence, while review protects uncertain enquiries. No live winner inferred from offline runs. Small template families limit generalisation. See docs/analysis.md for interpretation.