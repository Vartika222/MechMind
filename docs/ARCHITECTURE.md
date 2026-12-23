# MechMind — Architecture

## 1. System overview

```
                    ┌────────────────────────┐        ┌────────────────────────────┐
                    │  Mechanic app (Expo)   │        │ Web (React/Vite)           │
                    │  SQLite + outbox sync  │        │ owner console · customer   │
                    │  BLE ELM327 · audio    │        │ page · MechBench · VirtCar │
                    └───────────┬────────────┘        └──────────────┬─────────────┘
                                │ HTTPS (JWT)                        │ HTTPS (JWT / signed link)
                                ▼                                    ▼
                    ┌──────────────────────────────────────────────────────────────┐
                    │                 core-api  (FastAPI, Python 3.12)             │
                    │ tenants · users/RBAC · vehicles · jobs · sessions · estimates│
                    │ payments (Razorpay webhooks) · share links · audit log · sync│
                    └───────┬───────────────────────┬──────────────────────┬───────┘
                            │ internal REST          │ SQL                   │ S3 API
                            ▼                        ▼                       ▼
            ┌──────────────────────────────┐  ┌─────────────────────┐  ┌────────────────┐
            │  diag  (FastAPI, Python 3.12)│  │ PostgreSQL 16       │  │ Object storage │
            │  ├ extract  (LLM → symptoms) │──│  app schema         │  │ photos, audio  │
            │  ├ engine   (posterior, EIG) │  │  kg schema (graph)  │  └────────────────┘
            │  ├ retrieve (FTS + pgvector) │  │  rag schema (chunks)│
            │  ├ explain  (LLM, cited)     │  └─────────────────────┘
            │  └ safety   (rules, filters) │
            └──────┬──────────────┬────────┘
                   │              │
          ┌────────▼─────┐  ┌─────▼──────────┐        ┌──────────────────────────┐
          │ LLM provider │  │ Sarvam STT /   │        │ eval/ harness (Python)   │
          │ (adapter)    │  │ Whisper (adapt)│        │ CI + nightly, → Langfuse │
          └──────────────┘  └────────────────┘        │ → MechBench-IN static site│
                                                      └──────────────────────────┘
```

**Rule of thumb:** core-api owns *business state* (who, what, money, audit).
diag is *stateless reasoning* over the knowledge graph; it reads `kg`/`rag` schemas
and never writes business tables. Confirmed fixes flow back to `kg` via a nightly
prior-update job, not inline.

## 2. Services

### 2.1 core-api (FastAPI)

Modules (Python packages under `app/`, single deployable — a modular monolith; no microservice sprawl, with import boundaries between modules checked in CI):

| Module | Responsibility |
|---|---|
| `tenancy` | Garages, membership, row-level tenant scoping (`garage_id` on every row, enforced in one shared SQLAlchemy query helper) |
| `auth` | Verify phone-OTP JWT (Firebase Auth), map to user + role; issue short-lived signed customer links |
| `vehicles` | Make/model/year/fuel catalogue + garage vehicles |
| `jobs` | Job state machine, bays |
| `diagnosis` | Session orchestration: calls diag, persists every suggestion + mechanic action |
| `estimates` | Rate card, estimate drafts, line items, customer approvals |
| `payments` | Razorpay order/payment link, webhook verification, idempotency |
| `sync` | Mobile outbox ingestion: idempotent ops keyed by client-generated UUID |
| `audit` | Append-only log of AI outputs and human decisions |
| `media` | Pre-signed upload URLs |

State machines:

```
Job:       INTAKE → DIAGNOSING → AWAITING_APPROVAL → IN_REPAIR → DONE
                       │                 │                       ▲
                       └──► ESCALATED    └──► DECLINED ──────────┘(closed)

Estimate:  DRAFT → SENT → (PARTIALLY_)APPROVED → PAID | DECLINED | EXPIRED
Payment:   CREATED → AUTHORIZED → CAPTURED | FAILED | REFUNDED
```

### 2.2 diag (FastAPI)

| Endpoint | Purpose |
|---|---|
| `POST /v1/extract` | Transcript/text → candidate symptom IDs (+ spans) with LLM, constrained to the symptom vocabulary |
| `POST /v1/diagnose` | Evidence (vehicle, symptoms, DTCs, freeze frame, test results) → posterior over faults + next tests + safety flags |
| `POST /v1/explain` | Confirmed fix + evidence → mechanic summary + customer explanation (hi/en) with citations |
| `GET /v1/vocab` | Symptom/DTC/test vocab for the mobile app's offline cache |
| `GET /v1/health` | Liveness + KG version |

Every response carries `kg_version`, `engine_version`, `prompt_version` → stored by core-api for reproducibility.

## 3. Diagnostic engine

### 3.1 Knowledge graph (Postgres `kg` schema, edge tables)

```
fault(id, name, system, component_id, base_prior, safety_class)
component(id, name, system)
symptom(id, label_en, label_hi, icon, synonyms[])
dtc(code, description, system)                -- from OBDex (CC0)
test(id, name, steps_md, minutes, cost_inr, tools[], safety_class)
test_outcome(test_id, outcome)                 -- e.g. pass/fail, or value bands

fault_symptom(fault_id, symptom_id, p_given_fault, source)
fault_dtc(fault_id, dtc_code, p_given_fault, source)
test_outcome_prob(test_id, fault_id, outcome, p)   -- P(outcome | fault)
fault_prior_adj(fault_id, make, model, fuel, multiplier, n_confirmed)
```

`source` ∈ {obdex, nhtsa, team, mechanic_elicited, learned} — every number is traceable.

### 3.2 Scoring (naive Bayes with leak)

```
P(F | E) ∝ P(F | vehicle) · Π_e∈E  P(e | F)

P(F | vehicle)  = base_prior(F) × prior_adj(F, make, model, fuel)
P(e | F)        = edge prob if edge exists, else leak ε (e.g. 0.02)
absent symptom  = optional: (1 − P(e|F)) only for symptoms explicitly marked "not present"
```

Faults are mutually exclusive in v1 (single-fault assumption; documented limitation).
Posterior is temperature-calibrated on the eval set (fit T on held-out data).

### 3.3 Next-best test (expected information gain per cost)

```
H(F)        = − Σ P(f) log P(f)
EIG(t)      = H(F) − Σ_o P(o) · H(F | o),   P(o) = Σ_f P(o|f) P(f)
score(t)    = EIG(t) / (α·minutes(t) + β·cost_inr(t) + γ)

Stop  → recommend repair  when max P(f) ≥ τ_confirm (e.g. 0.85)
Stop  → escalate          when max score(t) < ε_info, or safety_class tripped
```

### 3.4 Where the LLM is (and isn't)

| Step | LLM? | Why |
|---|---|---|
| Speech → text | STT model | Sarvam (Hinglish) / Whisper baseline |
| Text → symptom IDs | **Yes**, constrained JSON over vocab | Language understanding |
| Ranking, confidence | **No** | Calibrated, auditable math |
| Test selection | **No** | EIG |
| Explanation + citations | **Yes**, grounded on retrieved chunks + engine output | Language generation |
| Safety | **No** (rules first; LLM classifier only as a second net) | Determinism |

### 3.5 Retrieval (supporting citations only)

- Corpus: OBDex entries, NHTSA TSB summaries/recalls, team-written test procedures, Wikibooks (CC BY-SA)
- Chunk with contextual header (vehicle/system/source); store in `rag.chunk(id, text, source, licence, tsv, embedding vector(768))`
- Hybrid: Postgres FTS (BM25-like `ts_rank_cd`) ∪ pgvector cosine → top 50 → reranker → top 5
- Exact-token boost for DTCs and part numbers

### 3.6 Learning loop

```
confirmed fix  ──►  core-api audit + session row
nightly job    ──►  aggregate confirmed (fault, make, model, fuel) counts
               ──►  Bayesian update of fault_prior_adj (Beta/Dirichlet smoothing)
               ──►  bump kg_version, re-run eval suite in CI → publish diff
```
Never update on unconfirmed or escalated sessions. Hold out a fixed eval split to avoid leakage.

## 4. Data model (app schema — core tables)

```
garage(id, name, city, lang, created_at)
app_user(id, phone, name, lang)
membership(user_id, garage_id, role)            -- MECHANIC | OWNER | ADMIN
vehicle(id, garage_id, make, model, year, fuel, reg_no_masked, odometer)
job(id, garage_id, vehicle_id, mechanic_id, status, bay, opened_at, closed_at)
complaint(id, job_id, transcript, lang, audio_key)
diag_session(id, job_id, kg_version, engine_version, prompt_version, status)
evidence(id, session_id, kind, ref, value, source, created_at)   -- symptom|dtc|freeze|test_result
suggestion(id, session_id, step, posterior_json, next_tests_json, safety_json)
confirmed_fix(id, session_id, fault_id, free_text, parts_json, mechanic_id)
rate_card(id, garage_id, operation_code, labour_inr)
part_price(id, garage_id, part_name, price_inr)
estimate(id, job_id, status, total_inr, lang, explainer_md, sent_at)
estimate_line(id, estimate_id, kind, description, qty, unit_inr, gst_pct, approved)
share_link(id, estimate_id, token_hash, expires_at, opened_at)
payment(id, estimate_id, provider, provider_ref, amount_inr, status)
audit_event(id, garage_id, actor_id, actor_kind, entity, entity_id, action, payload, at)
sync_op(client_op_id PK, user_id, op_type, payload, applied_at)
```

## 5. Key sequences

### 5.1 Diagnose loop

```
App            core-api                diag                 Postgres
 │ POST /jobs/{id}/evidence ─►│                                │
 │                            │ save evidence ───────────────► │
 │                            │ POST /v1/diagnose ─►│          │
 │                            │                     │ read kg ─►│
 │                            │                     │ posterior, EIG, safety
 │                            │◄── suggestion ──────│
 │                            │ save suggestion + audit ─────► │
 │◄── differential + next test│
 │ (mechanic runs test)       │
 │ POST evidence(test_result) ─► … repeat …
 │ POST /jobs/{id}/confirm-fix ─► save, job→AWAITING_APPROVAL (if estimate sent)
```

### 5.2 Estimate → customer → payment

```
Owner console ─► POST /estimates (draft from fix + rate card)
             ─► POST /estimates/{id}/explainer  → core-api → diag /v1/explain → owner edits
             ─► POST /estimates/{id}/send       → share_link token → wa.me URL returned
Customer     ─► GET  /c/{token}                 (public, rate-limited, token hashed in DB)
             ─► POST /c/{token}/approve {lines}
             ─► POST /c/{token}/pay             → Razorpay payment link / order
Razorpay     ─► POST /webhooks/razorpay         (HMAC verified, idempotent) → payment CAPTURED
```

### 5.3 Offline sync

- Mobile writes to SQLite + `outbox(client_op_id, op, payload, created_at)`
- On connectivity: batch `POST /sync` with ops in order; server applies idempotently by `client_op_id`
- Conflicts: server is source of truth for job status; mobile-generated evidence is append-only, so no merge conflicts
- Diagnose requires connectivity in v1; offline fallback = cached "top faults per DTC" table from `/v1/vocab`

## 6. Security & privacy

- Phone OTP via Firebase Auth → ID token → core-api verifies → 30-minute internal JWT holding only the user id. Garage and role are looked up per request, so removing someone works at once
- Rate limits live in Postgres (`app.rate_limit`, `app/platform/rate_limit.py`): logins per IP and per phone, requests per user. Any endpoint that costs money (LLM, speech) must also have a global daily cap
- SMS is sent by Firebase straight from the app, so core-api cannot limit it. Those guardrails are in [FIREBASE_SETUP.md](FIREBASE_SETUP.md)
- RBAC: mechanic (own jobs), owner (all garage data), admin (platform)
- Customer links: 128-bit random token, stored as SHA-256, 7-day expiry, scoped to one estimate
- Registration numbers masked at rest except last 4; no RC/VAHAN lookups (see SAFETY.md)
- core-api ↔ diag: private network + shared service token
- Audio/photos: private bucket, pre-signed URLs, 90-day retention default

## 7. Observability

- OpenTelemetry in core-api and diag → traces/metrics (Grafana Cloud free tier or GCP Cloud Trace)
- LLM calls traced in Langfuse (self-hosted) with prompt version, latency, tokens, cost
- Product metrics: diagnosis time, tests per session, verification rate, approval rate, comebacks

## 8. Deployment

| Env | Where |
|---|---|
| Local | docker compose (Postgres+pgvector, core-api, diag, Langfuse, MinIO) |
| Staging/Prod | GCP Cloud Run (core-api, diag), Cloud SQL Postgres 16 + pgvector, Cloud Storage, Vercel/Cloudflare Pages for web |
| Mobile | EAS Build → internal track on Play Store; Expo Updates for OTA JS fixes |

CI: GitHub Actions — lint/test per package, eval smoke suite on every PR touching `services/diag` or `data/`, full eval nightly.

## 9. Known limitations (v1, documented on purpose)

- Single-fault assumption
- Naive-Bayes independence between symptoms
- Generic (SAE) DTCs only; no OEM-specific P1xxx
- NHTSA data is US-fleet; priors are re-weighted by Indian confirmed fixes over time
- Diagnosis needs internet
