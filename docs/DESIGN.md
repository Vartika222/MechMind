# MechMind — Product Design

## 1. Product statement

MechMind is a diagnostic decision-support tool for small, owner-run Indian garages.
It does **not** tell the mechanic what is broken. It helps them prove it — fastest
test first — and then turns that proof into an estimate the customer trusts.

**Target outcome (v1, ~24 weeks):** 300+ simulated diagnostic sessions across 5
simulated garages (no real garages, decided 2026-12-26); a public MechBench-IN report (Top-3, calibration,
tests-to-diagnosis, safety recall vs two baselines); any recruiter can complete the
mechanic → customer flow in a browser sandbox in under 3 minutes.

## 2. Users

| Persona | Context | Wants | Fears |
|---|---|---|---|
| **Raju, mechanic** (primary) | 1–3 bay garage, learned on the job, Hindi/Hinglish, Android phone, greasy hands, patchy signal | Fix it right first time; look competent to the owner and customer | Being replaced or judged by an app; typing |
| **Sunil, garage owner** | Runs the garage, sets prices, talks to customers on WhatsApp | More approved jobs, fewer comebacks, less time on estimates | Software that exposes margins; tools staff won't use |
| **Priya, car owner** (customer) | Gets a call/WhatsApp with one number | Know what's wrong, why it costs that, whether it's safe to drive | Being overcharged; installing another app |
| **Recruiter / reviewer** (portfolio) | 3 minutes, laptop, no car | See the product work end to end and see evidence it's right | Toy demos with no users |

## 3. Design principles

1. **Test before part.** Every recommendation is a test, never "replace X" until evidence supports it.
2. **Show the evidence.** Each hypothesis shows *which* code/symptom/test supports it. Confidence comes from the model, never the LLM's self-report.
3. **Voice and icons first, text second.** Hindi/Hinglish UI; DTCs and part names stay in English (that's how mechanics talk).
4. **Works in a basement.** Job card and capture fully offline; sync later.
5. **Transparency as a sales tool.** The customer explainer is pitched to owners as "more approvals", not "policing".
6. **Mechanic gets the credit.** Verified diagnoses build the mechanic's record; the app is an assistant, not a supervisor.
7. **Fail safe.** Brakes, airbags, steering, fuel leak, fire/smoke, EV high-voltage → fixed escalation message, always.

## 4. Core flow (v1)

```
[1] New job        vehicle (make/model/year/fuel, odometer) — manual entry, no RC lookup
[2] Complaint      hold-to-talk Hinglish → symptom chips to confirm; or icon picker
[3] Codes          manual DTC entry (default) or BLE ELM327 scan (Mode 03 + freeze frame)
[4] Differential   ranked causes, confidence bars, evidence chips, safety banner if tripped
[5] Next test      "Do this next" card: why, how (steps), time, cost, expected outcomes
[6] Record result  one tap: pass / fail / value; optional photo
     ↺ repeat 4–6 until top cause ≥ threshold, or "escalate" when no test helps
[7] Confirm fix    what was actually wrong (may differ from top hypothesis), parts used
[8] Estimate       owner console drafts lines from rate card; owner edits, sends
[9] Customer link  wa.me share → explainer page (Hindi/English) → approve lines → UPI
[10] Close         payment status, job closed, session → verified dataset
```

## 5. Screens

### Mechanic app (Expo, Android first)

| Screen | Key elements |
|---|---|
| Today | Bay cards (job, status, time in bay), big "+ New job" |
| New job | Make → model → year pickers with logos, fuel chips (Petrol/Diesel/CNG/EV/E20), odometer numpad |
| Complaint | Hold-to-talk mic (large), transcript, confirmable **symptom chips**; icon picker tab (warning lights, smoke colour, noise location on car silhouette) |
| Codes | Code keypad with P/C/B/U prefix buttons, autocomplete + meaning; "Scan" button (BLE) with pairing sheet |
| Differential | Top 3–5 causes: bar + % + evidence chips; collapsed "others"; red safety banner when tripped |
| Next test | Title, why it helps ("separates coil vs plug"), steps, est. minutes & ₹, outcome buttons |
| Confirm fix | Picker of faults (pre-sorted by posterior) + "something else" free text/voice; parts used |
| My record | Verified jobs count, systems mastered (soft gamification, v2) |

Offline indicator always visible; queued actions show a small clock icon.

### Owner console (React web, desktop + mobile web)

| Screen | Key elements |
|---|---|
| Bays | Live job board (Kanban: Intake → Diagnosing → Awaiting approval → In repair → Done) |
| Job detail | Timeline of AI suggestions and mechanic decisions (audit), photos, confirmed fix |
| Estimate builder | Lines auto-drafted from fix + rate card; parts/labour/GST columns; "Send to customer" |
| Rate card | Labour rates per operation, parts price list (CSV import) |
| Dashboard | Avg diagnosis time, approval rate, comebacks (repeat within 30 days), revenue |
| Team | Mechanics, invites (phone OTP) |

### Customer explainer (no login, signed link, <200 KB)

1. Garage name + vehicle + date
2. **What we found** — 2–3 sentences in Hindi or English (toggle), generated from the confirmed fix, reviewed by owner
3. **How we checked** — test evidence (e.g. "Coil swap: misfire moved to cylinder 2"), photos
4. **Safe to drive?** — fixed copy from safety rules
5. **Estimate** — each line with approve/skip toggle, total updates live
6. **Approve & pay** — UPI (Razorpay test mode in v1) or "pay at garage"

### MechBench-IN site + Virtual Car (React, public)

- Landing: what MechMind is, 60-second video, "Try it" button
- **Virtual Car**: simulator picks a hidden fault; reviewer plays mechanic in a browser version of the mechanic flow; at the end sees the real cause, tests used vs optimal, and the customer page that would be sent
- **Results**: leaderboard (MechMind vs plain LLM vs classifier), reliability diagram, safety recall, dataset card, methodology

## 6. Language & content

- UI strings: `en`, `hi` in v1 (i18next). Regional (ta, te, mr, bn) via IndicTrans2 in v1.5.
- Mechanic-facing copy: short, imperative, Hinglish allowed ("Coil swap karo — cylinder 1 se 2").
- Customer copy: no jargon; every technical term has a one-line gloss.
- All LLM-generated customer text is shown to the owner before sending.

## 7. Accessibility & field constraints

- Tap targets ≥ 56 dp; primary actions bottom-anchored for one-handed use
- High contrast (sunlight); no information by colour alone
- Works on 3 GB RAM Android 10+; app size target < 40 MB
- Audio recorded on-device, uploaded when online; clear consent prompt

## 8. Out of scope for v1

Two-wheelers, EV high-voltage guidance, WhatsApp bot (Cloud API), parts marketplace,
GST e-invoicing, consumer "second opinion" app, fine-tuned models, regional languages beyond Hindi.
