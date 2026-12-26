# Field Research Kit (Weeks 1–3)

> **Not being run with real garages.** On 2026-12-26 the team chose to simulate all of this. See
> [research/simulated/RESULTS.md](../research/simulated/RESULTS.md) and the Week 3 gate in [PLANNING.md](PLANNING.md).
> The kit stays here in case a real mechanic volunteers. If so, tests B and C need to be bigger:
> about 100 diagnostic jobs for B, because one week at 3 garages gives only about 24.

The biggest risks are behavioural: will mechanics log results, will owners forward
transparent estimates, does voice beat tapping? Answer these before heavy engineering.

## 1. Garage interview (30 min, owner + 1 mechanic, in Hindi/Hinglish)

Warm-up
1. How many bays, mechanics, cars per day? Mix of petrol/diesel/CNG/EV?
2. What do you use today for job cards, estimates, payments? (paper / Excel / app / WhatsApp)

Diagnosis
3. Tell me about the last car that took a long time to diagnose. What happened, step by step?
4. Do you own a scanner? Which? What do you do after reading a code?
5. Where do you look things up when stuck? (senior mechanic, YouTube, WhatsApp groups, parts dealer)
6. How often does a replaced part not fix the problem? What happens then?

Estimates & trust
7. How do you tell the customer the cost? Verbal / written / WhatsApp?
8. How often do customers push back or go elsewhere? What do they ask?
9. Would showing the customer *how* you found the fault help or hurt? Why?

Technology
10. Would you speak into the phone while working? In which language?
11. What app did you try and stop using? Why?

Close
12. Would you try a free tool for 4 weeks if we visit weekly? Who here would use it?

Record: notes in `research/interviews/{garage-id}.md` (no customer data). Never promise features.

## 2. Wizard-of-Oz test B — will mechanics verify? (Week 2)

- 3 garages, 1 week. When a diagnostic job comes in, the mechanic WhatsApps a voice note (complaint + codes) to the team number.
- A teammate (with engine v0 or by hand from OBDex) replies within 10 min with a **differential card image**: top 3 causes, next test, two reply buttons as text ("1 = test passed, 2 = failed").
- At job end, ask: "What was actually wrong?" (one-tap list + "other").
- **Measure:** % jobs with a confirmed fix reported; reply latency; qualitative "was it useful?"
- **Pass:** ≥ 50% confirmed.

## 3. Wizard-of-Oz test C — will owners forward explainers? (Week 3)

- For 10 real completed jobs, hand-build an explainer page (simple HTML) with itemised lines and a plain Hindi explanation.
- Owner decides whether to forward to the customer.
- **Measure:** forward rate, customer open rate (link analytics), line approval rate, owner comments.
- **Pass:** owner forwards ≥ 6 of 10.

## 4. Gold-set agreement pilot (Week 3)

- Write 30 cases (EVALUATION.md format) from interview stories.
- Two mechanics label each independently (root cause + expected test outcomes).
- Compute Cohen's κ on fault and on system.
- **Pass:** κ ≥ 0.6 on fault; else use system-level labels + adjudication.

## 5. Speech probe (any week)

- Record 50 real complaint utterances in a working garage (with consent).
- Run Sarvam and Whisper; compare WER and, more importantly, symptom-chip accuracy and time-to-log vs typing.

## 6. Decision log template

```
## Decision: <title>  (date)
Evidence: <numbers from tests above>
Options: <A / B / C>
Decision: <chosen>
Consequence: <what changes in PLANNING.md>
```
