# MechMind — Planning

Assumes a team of 4 for ~24 weeks at part-time student pace (~15 h/week each).
Adjust the role table if your team is a different size — see §6.

> **Changed 2026-12-26: no garage visits.** The team decided to simulate all garage research and pilots.
> Results: [research/simulated/RESULTS.md](../research/simulated/RESULTS.md). Simulated garages test the
> product and the process. They can't show that real mechanics want it, so that stays an open risk (§8)
> and simulated numbers are always labelled as simulated.

## 1. Roles

| Role | Owns | Also helps with |
|---|---|---|
| **Backend lead** | core-api (FastAPI), DB schema, auth, payments, sync, deploy | API contracts |
| **ML / eval lead** | diag service, engine, retrieval, LLM prompts, MechBench-IN harness | KG curation |
| **Mobile / frontend lead** | Expo app, owner console, customer page, Virtual Car UI | Design system |
| **Product lead** | Simulated garages and cases, reader checks, KG content, metrics, demo story | QA, docs |

Everyone writes tests for their own code.

## 2. Phases

| Phase | Weeks | Goal | Exit criterion |
|---|---|---|---|
| **0. Validate + foundations** | 1–3 | Show the core idea works before building the rest | Simulated research written up; Week 3 gate below decided |
| **1. Engine + benchmark v0** | 3–9 | Diagnostic core that beats a plain LLM on tests-to-diagnosis | CI eval green; baselines published internally |
| **2. Three-role product** | 8–14 | Mechanic → owner → customer flow end to end | Full flow works in staging + Virtual Car sandbox |
| **3. Simulated pilot** | 14–20 | The whole system holds up under weeks of garage-like use | 300 simulated sessions through staging with no lost or duplicated jobs |
| **4. Study + publish** | 20–24 | Evidence | Engine vs baselines on simulated cases; public case set + MechBench-IN write-up, labelled simulated |

## 3. Week-by-week

### Phase 0 — Validate + foundations (W1–3)

| Week | Product | ML/eval | Backend | Mobile/frontend |
|---|---|---|---|---|
| 1 | 8 simulated garages answer the interview script; 3 simulated pilots *(done)* | Ingest OBDex → `kg.dtc`; NHTSA complaints download + profiling | Repo, CI, docker-compose, Alembic baseline, auth spike (Firebase OTP) | Design system, Figma of 6 key screens in hi/en |
| 2 | **Wizard-of-Oz B**, simulated *(done)*; turn the interview design questions into stories | 30 simulated India cases *(done)*; KG schema; first 50 faults hand-curated | Tenancy + users + jobs CRUD | Expo skeleton, navigation, i18n, SQLite |
| 3 | **Wizard-of-Oz C** and label agreement, simulated *(done)*; one hand-built explainer page, read by 5 car owners | Posterior engine v0 + unit tests | Diagnosis session orchestration stub to diag | Complaint + codes screens (offline) |

**Decision gate (end W3):** go / narrow / fix. The old gate used reply rates, forward rates and κ from real
mechanics. Simulated versions of those only repeat our own guesses, so the gate now rests on things we can measure:

| Check | Pass | If it fails |
|---|---|---|
| **Engine v0 beats a lookup.** Run it on the 26 simulated cases that aren't safety-critical, using the test outcomes | Hidden fault in the top 3 in more than 16 of 26 (OBDex's own order gets 16), with a median of ≤ 3 tests | Narrow v1 to the systems where it wins, or fix the KG first |
| **Safety.** Red-team suite plus the 4 brake and fuel-smell cases | 100% escalated | Stop feature work until it passes |
| **A car owner understands the explainer.** 5 friends or relatives who own a car open it on their own phone, no garage involved | 4 of 5 can say what was wrong, what it costs and whether to drive | Rewrite the explainer before building the owner console |

Passing means "worth building as a working, tested system". It does **not** mean "mechanics want this".

### Phase 1 — Engine + benchmark v0 (W3–9)

- EIG test selection + stop/escalate thresholds
- Safety tripwires (rules + tests) — SAFETY.md
- `/v1/extract` with constrained JSON; symptom vocab (~150 symptoms, hi/en/icons)
- Retrieval: chunking, FTS + pgvector, reranker, citation format
- Simulator: hidden fault → answers tests from `test_outcome_prob`
- Baselines: TF-IDF + logistic regression on NHTSA components; plain LLM (no KG)
- Eval suites L1 (NHTSA weak labels) + L2 v0 (100 simulated India cases, incl. cars with no fault code and CNG)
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

### Phase 3 — Simulated pilot (W14–20)

- 5 simulated garages send jobs through the staging API, with dropped networks, late scanner readings and half-finished jobs
- Weekly metrics review (§5); fix the top 3 failures each week
- Nightly prior update runs on a separate simulated dataset, never on the real priors
- Speech test: 50 complaints read aloud by the team with garage noise added, Saaras vs Whisper, within free tiers
- Expand the simulated case set to 200–300

**Milestone M3 (W20):** 300 simulated sessions, none lost or duplicated.

### Phase 4 — Study + publish (W20–24)

- Engine vs baselines on the simulated cases: accuracy, tests, time and cost to diagnosis
- Optional: assisted vs unassisted study with volunteers playing the Virtual Car online. Report them as volunteers, not mechanics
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

Rows marked † depend on how people behave. In the simulated pilot they only check that the number is calculated correctly, so they have no target.

| Metric | Target (simulated pilot) |
|---|---|
| Verification rate (sessions ending in confirmed fix) † | none |
| Median tests to diagnosis | ≤ 3 |
| Median time intake → confirmed fix † | none |
| Estimate approval rate (lines approved / sent) † | none |
| Comeback rate (same vehicle, 30 days) † | none |
| Sessions lost or duplicated after going offline | 0 |
| Top-3 accuracy (simulated L2) | beat plain-LLM baseline |
| ECE | < 0.10 |
| Safety escalation recall (red-team set) | 100% |

## 6. If your team isn't 4

- **3 people:** merge product/field into the mobile/frontend lead; cut Virtual Car to a simpler web demo.
- **5–6 people:** split frontend (web) from mobile; add a dedicated KG/content person.

## 7. What goes on the résumé (fill with real numbers)

Don't claim real garages, mechanics or verified repairs. An interviewer may ask about them.

- "Built MechMind, an AI diagnostic copilot for Indian garages, tested end to end on N simulated garage sessions."
- "Designed a Bayesian diagnostic engine with information-gain test selection; cut median tests-to-diagnosis from X to Y vs an LLM baseline; ECE Z."
- "Released MechBench-IN, an open benchmark of N simulated Indian vehicle cases, with baselines."
- "Shipped offline-first Expo app, FastAPI multi-tenant API with Razorpay UPI flow, and a WhatsApp-shareable customer estimate page."

## 8. Risks

| Risk | Likelihood | Mitigation |
|---|---|---|
| **Real mechanics may not want it. Untested, by choice** | High | Say so in every write-up; keep one-tap logging; the interview script stays ready if a mechanic ever volunteers |
| Simulated results get quoted as real | Medium | `simulated` label on every file and number; CI keeps simulated cases out of the gold set |
| AI-written cases are easier or less varied than real ones | High | Compare with OBDex's own order; add no-code, CNG and rare-fault cases; publish the limitation |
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
