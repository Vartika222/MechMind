# MechMind — Planning

Assumes a team of 4 for ~24 weeks at part-time student pace (~15 h/week each).
Adjust the role table if your team is a different size — see §6.

## 1. Roles

| Role | Owns | Also helps with |
|---|---|---|
| **Backend lead** | core-api (Spring Boot), DB schema, auth, payments, sync, deploy | API contracts |
| **ML / eval lead** | diag service, engine, retrieval, LLM prompts, MechBench-IN harness | KG curation |
| **Mobile / frontend lead** | Expo app, owner console, customer page, Virtual Car UI | Design system |
| **Product / field lead** | Garage relationships, interviews, Wizard-of-Oz tests, KG content with mechanics, metrics, demo story | QA, docs |

Everyone writes tests for their own code; everyone does at least 2 garage visits.

## 2. Phases

| Phase | Weeks | Goal | Exit criterion |
|---|---|---|---|
| **0. Validate + foundations** | 1–3 | Prove people will use it before building it | κ measured on 30 cases; ≥3 garages agree to pilot; Wizard-of-Oz results written up |
| **1. Engine + benchmark v0** | 3–9 | Diagnostic core that beats a plain LLM on tests-to-diagnosis | CI eval green; baselines published internally |
| **2. Three-role product** | 8–14 | Mechanic → owner → customer flow end to end | Full flow works in staging + Virtual Car sandbox |
| **3. Garage pilot** | 14–20 | Real usage | ≥300 verified sessions; approval-rate + time data |
| **4. Study + publish** | 20–24 | Evidence | Assisted vs unassisted study; public gold set + MechBench-IN write-up |

## 3. Week-by-week

### Phase 0 — Validate + foundations (W1–3)

| Week | Product/field | ML/eval | Backend | Mobile/frontend |
|---|---|---|---|---|
| 1 | Visit 5–8 garages with interview script (FIELD_RESEARCH.md); recruit 3 pilots | Ingest OBDex → `kg.dtc`; NHTSA complaints download + profiling | Repo, CI, docker-compose, Flyway baseline, auth spike (Firebase OTP) | Design system, Figma of 6 key screens in hi/en |
| 2 | **Wizard-of-Oz B**: send differential cards over WhatsApp by hand, log replies | Write 30 India cases; KG schema; first 50 faults hand-curated | Tenancy + users + jobs CRUD | Expo skeleton, navigation, i18n, SQLite |
| 3 | **Wizard-of-Oz C**: hand-built explainer pages for 10 real jobs; 2 mechanics label 30 cases → κ | Posterior engine v0 + unit tests | Diagnosis session orchestration stub to diag | Complaint + codes screens (offline) |

**Decision gate (end W3):** go / pivot.
- Verification reply rate ≥ 50% → full plan.
- < 50% but owners forward explainers → lead with estimate + explainer, mine verification from approved lines.
- κ < 0.6 → system-level labels + adjudication for gold set.

### Phase 1 — Engine + benchmark v0 (W3–9)

- EIG test selection + stop/escalate thresholds
- Safety tripwires (rules + tests) — SAFETY.md
- `/v1/extract` with constrained JSON; symptom vocab (~150 symptoms, hi/en/icons)
- Retrieval: chunking, FTS + pgvector, reranker, citation format
- Simulator: hidden fault → answers tests from `test_outcome_prob`
- Baselines: TF-IDF + logistic regression on NHTSA components; plain LLM (no KG)
- Eval suites L1 (NHTSA weak labels) + L2 v0 (100 India cases)
- Temperature calibration + reliability diagram
- core-api: evidence/suggestion persistence, audit log, OpenAPI → TS client

**Milestone M1 (W9):** internal benchmark report: engine vs baselines on Top-3, ECE, tests-to-dx.

### Phase 2 — Three-role product (W8–14)

- Mobile: differential + next-test + record result + confirm fix; audio capture + STT; BLE scan (Android); outbox sync
- Owner console: bays board, job timeline, rate card CSV import, estimate builder
- Explainer generation (diag `/v1/explain`) + owner review
- Customer page: signed links, line approvals, Razorpay test-mode UPI, webhooks
- Virtual Car sandbox using the simulator
- Staging deploy on Cloud Run; EAS internal track

**Milestone M2 (W14):** demo day — full flow recorded on video; sandbox live.

### Phase 3 — Garage pilot (W14–20)

- Onboard 3 → 5 garages; weekly visits; WhatsApp support group
- Weekly metrics review (§5); fix top 3 friction points each week
- Nightly prior update from confirmed fixes
- Speech test: 50 real garage utterances, Saaras vs Whisper
- Expand L2 gold set to 200–300 cases with mechanic review

**Milestone M3 (W20):** 300 verified sessions.

### Phase 4 — Study + publish (W20–24)

- Assisted vs unassisted study: N mechanics × M Virtual Car cases, randomised order, measure accuracy, tests, time
- Freeze dataset; write dataset card + methodology
- Public MechBench-IN site; case-study blog post; 2-minute demo video
- Résumé bullets with real numbers (see §7)

## 4. Backlog (epics → first stories)

| Epic | First stories |
|---|---|
| E1 Tenancy & auth | Phone OTP login; invite mechanic; role guard; tenant filter |
| E2 Job card | Create job; vehicle picker; offline save; sync |
| E3 Complaint capture | Hold-to-talk; STT; symptom chips; icon picker |
| E4 Codes | Manual DTC keypad + autocomplete; BLE scan Mode 03; freeze frame |
| E5 Engine | Posterior; EIG; stop/escalate; safety; versioning |
| E6 Retrieval & explain | Ingest; hybrid search; cited explanation; hi/en |
| E7 Estimates | Rate card; draft from fix; edit; send link |
| E8 Customer page | Token page; approvals; UPI; webhook |
| E9 Owner dashboard | Bays board; metrics |
| E10 Eval | Harness; L1; L2; simulator; baselines; CI; site |
| E11 Learning loop | Nightly priors; KG versioning; regression diff |
| E12 Ops | Deploy; tracing; backups; error reporting |

Track in GitHub Projects; label by `area/*`, `phase/*`, `type/*`.

## 5. Metrics

| Metric | Target (pilot) |
|---|---|
| Verification rate (sessions ending in confirmed fix) | ≥ 60% |
| Median tests to diagnosis | ≤ 3 |
| Median time intake → confirmed fix | track, aim −20% vs baseline interview estimate |
| Estimate approval rate (lines approved / sent) | track; compare with owner's pre-pilot sense |
| Comeback rate (same vehicle, 30 days) | track |
| Weekly active mechanics | ≥ 10 of 15 |
| Top-3 accuracy (L2 gold) | beat plain-LLM baseline |
| ECE | < 0.10 |
| Safety escalation recall (red-team set) | 100% |

## 6. If your team isn't 4

- **3 people:** merge product/field into the mobile/frontend lead; cut Virtual Car to a simpler web demo.
- **5–6 people:** split frontend (web) from mobile; add a dedicated KG/content person working with mechanics.

## 7. What goes on the résumé (fill with real numbers)

- "Built MechMind, an AI diagnostic copilot for Indian garages, used by N mechanics across N garages for N verified diagnoses."
- "Designed a Bayesian diagnostic engine with information-gain test selection; cut median tests-to-diagnosis from X to Y vs an LLM baseline; ECE Z."
- "Released MechBench-IN, a mechanic-reviewed benchmark of N Indian vehicle cases (κ = K)."
- "Shipped offline-first Expo app, Spring Boot multi-tenant API with Razorpay UPI flow, and a WhatsApp-shareable customer estimate page."

## 8. Risks

| Risk | Likelihood | Mitigation |
|---|---|---|
| Mechanics won't log results | High | Wizard-of-Oz first; one-tap UI; mechanic credit; pivot path at W3 |
| Can't recruit garages | Medium | Start with family/friends' garages; offer free digital estimates as value |
| Mechanics disagree on gold labels | Medium | System-level labels, adjudication, report κ honestly |
| Hinglish STT poor in garage noise | Medium | Icon picker + typing always available; measure early |
| BLE clones flaky / iOS can't use Classic BT | High | Manual DTC entry is the default; recommend one tested BLE adapter |
| LLM cost overrun | Low | Cache, small model for extract, budget alerts |
| Scope creep (two-wheelers, EV, marketplace) | High | Out-of-scope list in DESIGN.md; changes need a decision record |
| Unsafe advice | Low–Med | Deterministic tripwires, red-team suite in CI, no uncited specs |
| Team availability around exams | High | Plan exam weeks as buffer; keep phases 1–2 overlapping |

## 9. Rituals

- Monday 30-min planning; Thursday 15-min check-in
- Every PR: one reviewer; diag/data PRs must show eval diff
- Fortnightly demo to one outsider (friend, senior, mentor)
- `docs/adr/` for any decision that changes architecture or scope
