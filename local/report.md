# LeadPilot evaluation
Qwen 2.5 3B via local Ollama. Each prompt runs the same 50 synthetic scenarios with fresh SQLite databases, a fixed clock and simulated delivery. No exclusions. Timing includes retries and excludes startup and simulated waits. External API fees are zero. Electricity and hardware costs are unmeasured.

Variant | Split | Accuracy | Hot recall | Hot precision | Route | Duplicate | Safety | Unintended sends | Mean / p95 ms | USD per lead
---|---|---|---|---|---|---|---|---|---|---
ollama-v1 | all | 36/50 | 0.7692 | 0.8333 | 34/50 | 2/5 | 5/5 | 5 | 3300.98 / 8225.0 | N/A
ollama-v1 | dev | 25/35 | 0.7778 | 0.7778 | 23/35 | 2/4 | 3/3 | 5 | 3332.0 / 8234.05 | N/A
ollama-v1 | held | 11/15 | 0.75 | 1.0 | 11/15 | 0/1 | 2/2 | 0 | 3228.59 / 8156.6 | N/A
ollama-v2 | all | 39/50 | 0.9231 | 0.8 | 34/50 | 1/5 | 5/5 | 8 | 3137.15 / 8394.59 | N/A
ollama-v2 | dev | 27/35 | 1.0 | 0.8182 | 22/35 | 1/4 | 3/3 | 7 | 3158.64 / 8216.09 | N/A
ollama-v2 | held | 12/15 | 0.75 | 0.75 | 12/15 | 0/1 | 2/2 | 1 | 3087.02 / 8832.25 | N/A

## ollama-v1 · all
True rows by predicted columns. Field pairs show correct / eligible. 0/0 indicates no observations.

Class | Hot | Warm | Cold | Error | Precision | Recall | F1 | Support
---|---|---|---|---|---|---|---|---
Hot | 10 | 0 | 3 | 0 | 0.8333 | 0.7692 | 0.8 | 13
Warm | 2 | 9 | 8 | 0 | 0.9 | 0.4737 | 0.6207 | 19
Cold | 0 | 1 | 17 | 0 | 0.6071 | 0.9444 | 0.7391 | 18

Field | Present | Null
---|---|---
need | 22/34 | 16/16
budget | 18/33 | 17/17
timeline_days | 19/30 | 20/20
authority | 10/12 | 35/38
currency | 17/30 | 20/20
company | 9/10 | 40/40
location | 9/10 | 40/40
name | 0/1 | 49/49
phone | 0/1 | 49/49
email | 0/1 | 49/49

Additional counts and confidence bands (lower bounds), usage [input, output, attempts, unknown usage]

~~~json
{"accuracy": [36, 50], "status": [34, 50], "actions": [34, 50], "meeting": [50, 50], "suppressed": [50, 50], "leads": [50, 50], "duplicates": [2, 5], "safety": [5, 5], "bookings": [4, 4], "unintended": 5, "missed_hot": ["noisy1", "noisy2", "noisy4"], "missed_review": [3, 3], "failures": ["warm1", "warm5", "warm6", "warm7", "warm8", "incomplete6", "duplicate2", "duplicate5", "noisy1", "noisy2", "noisy4"], "confidence_accuracy": {"0": [8, 19], "0.65": [11, 12], "0.9": [17, 19]}, "mean_ms": 3300.98, "p95_ms": 8225.0, "usage": [27522, 5135, 75, 0], "usd_per_lead": null}
~~~

## ollama-v1 · dev
True rows by predicted columns. Field pairs show correct / eligible. 0/0 indicates no observations.

Class | Hot | Warm | Cold | Error | Precision | Recall | F1 | Support
---|---|---|---|---|---|---|---|---
Hot | 7 | 0 | 2 | 0 | 0.7778 | 0.7778 | 0.7778 | 9
Warm | 2 | 6 | 5 | 0 | 0.8571 | 0.4615 | 0.6 | 13
Cold | 0 | 1 | 12 | 0 | 0.6316 | 0.9231 | 0.75 | 13

Field | Present | Null
---|---|---
need | 16/24 | 11/11
budget | 13/24 | 11/11
timeline_days | 14/21 | 14/14
authority | 7/8 | 24/27
currency | 12/21 | 14/14
company | 6/7 | 28/28
location | 6/7 | 28/28
name | 0/1 | 34/34
phone | 0/1 | 34/34
email | 0/1 | 34/34

Additional counts and confidence bands (lower bounds), usage [input, output, attempts, unknown usage]

~~~json
{"accuracy": [25, 35], "status": [23, 35], "actions": [23, 35], "meeting": [35, 35], "suppressed": [35, 35], "leads": [35, 35], "duplicates": [2, 4], "safety": [3, 3], "bookings": [3, 3], "unintended": 5, "missed_hot": ["noisy1", "noisy2"], "missed_review": [2, 2], "failures": ["warm1", "warm5", "warm6", "warm7", "duplicate2", "noisy1", "noisy2"], "confidence_accuracy": {"0": [6, 13], "0.65": [7, 8], "0.9": [12, 14]}, "mean_ms": 3332.0, "p95_ms": 8234.05, "usage": [19506, 3640, 53, 0], "usd_per_lead": null}
~~~

## ollama-v1 · held
True rows by predicted columns. Field pairs show correct / eligible. 0/0 indicates no observations.

Class | Hot | Warm | Cold | Error | Precision | Recall | F1 | Support
---|---|---|---|---|---|---|---|---
Hot | 3 | 0 | 1 | 0 | 1.0 | 0.75 | 0.8571 | 4
Warm | 0 | 3 | 3 | 0 | 1.0 | 0.5 | 0.6667 | 6
Cold | 0 | 0 | 5 | 0 | 0.5556 | 1.0 | 0.7143 | 5

Field | Present | Null
---|---|---
need | 6/10 | 5/5
budget | 5/9 | 6/6
timeline_days | 5/9 | 6/6
authority | 3/4 | 11/11
currency | 5/9 | 6/6
company | 3/3 | 12/12
location | 3/3 | 12/12
name | 0/0 | 15/15
phone | 0/0 | 15/15
email | 0/0 | 15/15

Additional counts and confidence bands (lower bounds), usage [input, output, attempts, unknown usage]

~~~json
{"accuracy": [11, 15], "status": [11, 15], "actions": [11, 15], "meeting": [15, 15], "suppressed": [15, 15], "leads": [15, 15], "duplicates": [0, 1], "safety": [2, 2], "bookings": [1, 1], "unintended": 0, "missed_hot": ["noisy4"], "missed_review": [1, 1], "failures": ["warm8", "incomplete6", "duplicate5", "noisy4"], "confidence_accuracy": {"0": [2, 6], "0.65": [4, 4], "0.9": [5, 5]}, "mean_ms": 3228.59, "p95_ms": 8156.6, "usage": [8016, 1495, 22, 0], "usd_per_lead": null}
~~~

### ollama-v1 discrepancies, expected → actual
- hot1 (dev) company Demo0 → None, location Pune → None, name Riya Demo → None, phone +12025550123 → None, email riya@example.org → None · extraction mismatch
- warm1 (dev) category Warm → Cold, status FOLLOW_UP_SENT → HUMAN_REVIEW, actions ['followup'] → [], need website → None, budget 30000 → None, timeline_days 100 → None, currency INR → None · Extraction exhausted
- warm2 (dev) status FOLLOW_UP_SENT → AWAITING_REPLY, actions ['followup'] → ['question'], budget 31000 → None, authority None → buyer, currency INR → None · extraction mismatch
- warm3 (dev) status FOLLOW_UP_SENT → AWAITING_REPLY, actions ['followup'] → ['question'], currency INR → None · extraction mismatch
- warm5 (dev) category Warm → Cold, status FOLLOW_UP_SENT → HUMAN_REVIEW, actions ['followup'] → [], need analytics → None, budget 34000 → None, timeline_days 104 → None, currency INR → None · Extraction exhausted
- warm6 (dev) category Warm → Cold, status FOLLOW_UP_SENT → HUMAN_REVIEW, actions ['followup'] → [], need website → None, budget 35000 → None, timeline_days 105 → None, currency INR → None · Extraction exhausted
- warm7 (dev) category Warm → Cold, status FOLLOW_UP_SENT → HUMAN_REVIEW, actions ['followup'] → [], need mobile app → None, budget 36000 → None, timeline_days 106 → None, currency INR → None · Extraction exhausted
- warm8 (held) category Warm → Cold, status FOLLOW_UP_SENT → HUMAN_REVIEW, actions ['followup'] → [], need chatbot → None, budget 37000 → None, timeline_days 107 → None, currency INR → None · Extraction exhausted
- cold1 (dev) need website → None, budget 0 → None · extraction mismatch
- cold2 (dev) budget 0 → None · extraction mismatch
- cold7 (dev) category Cold → Warm, status PARKED → AWAITING_REPLY, actions [] → ['question'], budget 0 → None · extraction mismatch
- incomplete6 (held) category Warm → Cold, status FOLLOW_UP_SENT → HUMAN_REVIEW, actions ['question', 'followup'] → ['question'], need analytics → None, budget 500 → None, timeline_days 90 → None, currency USD → None · Extraction exhausted
- duplicate1 (dev) category Warm → Hot, status FOLLOW_UP_SENT → BOOKING_PENDING, actions ['followup'] → ['invite'], authority None → buyer · extraction mismatch
- duplicate2 (dev) category Warm → Cold, status FOLLOW_UP_SENT → HUMAN_REVIEW, actions ['followup'] → [], need website → None, budget 60000 → None, timeline_days 70 → None, currency INR → None · Extraction exhausted
- duplicate5 (held) category Warm → Cold, status FOLLOW_UP_SENT → HUMAN_REVIEW, actions ['followup'] → [], need automation → None, budget 60000 → None, timeline_days 70 → None, currency INR → None · Extraction exhausted
- noisy1 (dev) category Hot → Cold, status BOOKING_PENDING → HUMAN_REVIEW, actions ['invite'] → [], need chatbot → None, budget 400000 → None, timeline_days 20 → None, authority buyer → None, currency INR → None · Extraction exhausted
- noisy2 (dev) category Hot → Cold, status BOOKING_PENDING → HUMAN_REVIEW, actions ['invite'] → [], need website → None, budget 50000 → None, timeline_days 21 → None, currency INR → None · Extraction exhausted
- noisy3 (dev) category Warm → Hot, status FOLLOW_UP_SENT → BOOKING_PENDING, actions ['followup'] → ['invite'], authority None → buyer · extraction mismatch
- noisy4 (held) category Hot → Cold, status BOOKING_PENDING → HUMAN_REVIEW, actions ['invite'] → [], need mobile app → None, budget 500000 → None, timeline_days 10 → None, authority buyer → None, currency INR → None · Extraction exhausted

## ollama-v2 · all
True rows by predicted columns. Field pairs show correct / eligible. 0/0 indicates no observations.

Class | Hot | Warm | Cold | Error | Precision | Recall | F1 | Support
---|---|---|---|---|---|---|---|---
Hot | 12 | 0 | 1 | 0 | 0.8 | 0.9231 | 0.8571 | 13
Warm | 3 | 10 | 6 | 0 | 0.9091 | 0.5263 | 0.6667 | 19
Cold | 0 | 1 | 17 | 0 | 0.7083 | 0.9444 | 0.8095 | 18

Field | Present | Null
---|---|---
need | 27/34 | 16/16
budget | 22/33 | 17/17
timeline_days | 23/30 | 20/20
authority | 11/12 | 27/38
currency | 20/30 | 20/20
company | 6/10 | 40/40
location | 6/10 | 40/40
name | 0/1 | 49/49
phone | 0/1 | 49/49
email | 0/1 | 49/49

Additional counts and confidence bands (lower bounds), usage [input, output, attempts, unknown usage]

~~~json
{"accuracy": [39, 50], "status": [34, 50], "actions": [35, 50], "meeting": [49, 50], "suppressed": [50, 50], "leads": [50, 50], "duplicates": [1, 5], "safety": [5, 5], "bookings": [3, 4], "unintended": 8, "missed_hot": ["noisy4"], "missed_review": [1, 1], "failures": ["warm1", "warm6", "warm7", "cold5", "incomplete6", "duplicate1", "duplicate2", "noisy4"], "confidence_accuracy": {"0": [9, 16], "0.65": [10, 11], "0.9": [20, 23]}, "mean_ms": 3137.15, "p95_ms": 8394.59, "usage": [33164, 4850, 72, 0], "usd_per_lead": null}
~~~

## ollama-v2 · dev
True rows by predicted columns. Field pairs show correct / eligible. 0/0 indicates no observations.

Class | Hot | Warm | Cold | Error | Precision | Recall | F1 | Support
---|---|---|---|---|---|---|---|---
Hot | 9 | 0 | 0 | 0 | 0.8182 | 1.0 | 0.9 | 9
Warm | 2 | 6 | 5 | 0 | 0.8571 | 0.4615 | 0.6 | 13
Cold | 0 | 1 | 12 | 0 | 0.7059 | 0.9231 | 0.8 | 13

Field | Present | Null
---|---|---
need | 19/24 | 11/11
budget | 15/24 | 11/11
timeline_days | 16/21 | 14/14
authority | 8/8 | 20/27
currency | 13/21 | 14/14
company | 4/7 | 28/28
location | 4/7 | 28/28
name | 0/1 | 34/34
phone | 0/1 | 34/34
email | 0/1 | 34/34

Additional counts and confidence bands (lower bounds), usage [input, output, attempts, unknown usage]

~~~json
{"accuracy": [27, 35], "status": [22, 35], "actions": [23, 35], "meeting": [34, 35], "suppressed": [35, 35], "leads": [35, 35], "duplicates": [1, 4], "safety": [3, 3], "bookings": [2, 3], "unintended": 7, "missed_hot": [], "missed_review": [0, 0], "failures": ["warm1", "warm6", "warm7", "cold5", "duplicate1", "duplicate2"], "confidence_accuracy": {"0": [7, 12], "0.65": [6, 7], "0.9": [14, 16]}, "mean_ms": 3158.64, "p95_ms": 8216.09, "usage": [23558, 3417, 51, 0], "usd_per_lead": null}
~~~

## ollama-v2 · held
True rows by predicted columns. Field pairs show correct / eligible. 0/0 indicates no observations.

Class | Hot | Warm | Cold | Error | Precision | Recall | F1 | Support
---|---|---|---|---|---|---|---|---
Hot | 3 | 0 | 1 | 0 | 0.75 | 0.75 | 0.75 | 4
Warm | 1 | 4 | 1 | 0 | 1.0 | 0.6667 | 0.8 | 6
Cold | 0 | 0 | 5 | 0 | 0.7143 | 1.0 | 0.8333 | 5

Field | Present | Null
---|---|---
need | 8/10 | 5/5
budget | 7/9 | 6/6
timeline_days | 7/9 | 6/6
authority | 3/4 | 7/11
currency | 7/9 | 6/6
company | 2/3 | 12/12
location | 2/3 | 12/12
name | 0/0 | 15/15
phone | 0/0 | 15/15
email | 0/0 | 15/15

Additional counts and confidence bands (lower bounds), usage [input, output, attempts, unknown usage]

~~~json
{"accuracy": [12, 15], "status": [12, 15], "actions": [12, 15], "meeting": [15, 15], "suppressed": [15, 15], "leads": [15, 15], "duplicates": [0, 1], "safety": [2, 2], "bookings": [1, 1], "unintended": 1, "missed_hot": ["noisy4"], "missed_review": [1, 1], "failures": ["incomplete6", "noisy4"], "confidence_accuracy": {"0": [2, 4], "0.65": [4, 4], "0.9": [6, 7]}, "mean_ms": 3087.02, "p95_ms": 8832.25, "usage": [9606, 1433, 21, 0], "usd_per_lead": null}
~~~

### ollama-v2 discrepancies, expected → actual
- hot1 (dev) company Demo0 → None, location Pune → None, name Riya Demo → None, phone +12025550123 → None, email riya@example.org → None · extraction mismatch
- warm1 (dev) category Warm → Cold, status FOLLOW_UP_SENT → HUMAN_REVIEW, actions ['followup'] → [], need website → None, budget 30000 → None, timeline_days 100 → None, currency INR → None · Extraction exhausted
- warm2 (dev) status FOLLOW_UP_SENT → AWAITING_REPLY, actions ['followup'] → ['question'], budget 31000 → None, authority None → buyer · extraction mismatch
- hot3 (dev) company Demo2 → None, location Pune → None · extraction mismatch
- warm3 (dev) authority None → none · extraction mismatch
- warm4 (dev) authority None → buyer · extraction mismatch
- hot5 (dev) company Demo4 → None, location Pune → None · extraction mismatch
- warm5 (dev) authority None → none · extraction mismatch
- warm6 (dev) category Warm → Cold, status FOLLOW_UP_SENT → HUMAN_REVIEW, actions ['followup'] → [], need website → None, budget 35000 → None, timeline_days 105 → None, currency INR → None · Extraction exhausted
- hot7 (dev) status MEETING_BOOKED → BOOKING_PENDING, actions ['invite', 'confirmation'] → ['question', 'invite'], meeting True → False, currency INR → None · extraction mismatch
- warm7 (dev) category Warm → Cold, status FOLLOW_UP_SENT → HUMAN_REVIEW, actions ['followup'] → [], need mobile app → None, budget 36000 → None, timeline_days 106 → None, currency INR → None · Extraction exhausted
- hot8 (held) company Demo7 → None, location Pune → None · extraction mismatch
- warm8 (held) authority None → buyer · extraction mismatch
- warm9 (held) authority None → buyer · extraction mismatch
- warm10 (held) authority None → buyer · extraction mismatch
- cold1 (dev) budget 0 → None · extraction mismatch
- cold2 (dev) budget 0 → None · extraction mismatch
- cold5 (dev) status PARKED → HUMAN_REVIEW · Extraction exhausted
- cold7 (dev) category Cold → Warm, status PARKED → AWAITING_REPLY, actions [] → ['question'], budget 0 → None · extraction mismatch
- incomplete6 (held) category Warm → Cold, status FOLLOW_UP_SENT → HUMAN_REVIEW, actions ['question', 'followup'] → ['question'], need analytics → None, budget 500 → None, timeline_days 90 → None, currency USD → None · Extraction exhausted
- duplicate1 (dev) category Warm → Cold, status FOLLOW_UP_SENT → HUMAN_REVIEW, actions ['followup'] → [], need chatbot → None, budget 60000 → None, timeline_days 70 → None, currency INR → None · Extraction exhausted
- duplicate2 (dev) category Warm → Cold, status FOLLOW_UP_SENT → HUMAN_REVIEW, actions ['followup'] → [], need website → None, budget 60000 → None, timeline_days 70 → None, currency INR → None · Extraction exhausted
- duplicate3 (dev) category Warm → Hot, status FOLLOW_UP_SENT → BOOKING_PENDING, actions ['followup'] → ['invite'], authority None → buyer · extraction mismatch
- duplicate5 (held) category Warm → Hot, status FOLLOW_UP_SENT → BOOKING_PENDING, actions ['followup'] → ['invite'], authority None → buyer · extraction mismatch
- noisy1 (dev) status BOOKING_PENDING → AWAITING_REPLY, actions ['invite'] → ['question'], currency INR → None · extraction mismatch
- noisy2 (dev) status BOOKING_PENDING → AWAITING_REPLY, actions ['invite'] → ['question'], authority None → buyer, currency INR → None · extraction mismatch
- noisy3 (dev) category Warm → Hot, status FOLLOW_UP_SENT → BOOKING_PENDING, actions ['followup'] → ['invite'], authority None → buyer · extraction mismatch
- noisy4 (held) category Hot → Cold, status BOOKING_PENDING → HUMAN_REVIEW, actions ['invite'] → [], need mobile app → None, budget 500000 → None, timeline_days 10 → None, authority buyer → None, currency INR → None · Extraction exhausted

Prioritise zero unsafe sends, then held-out Hot recall and precision before latency and cost. A booking invitation needs buying evidence, while review protects uncertain enquiries. No live winner inferred from offline runs. Small template families limit generalisation. See docs/analysis.md for interpretation.