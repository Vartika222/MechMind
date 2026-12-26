# MechMind

**Verified vehicle diagnosis for India's independent garages.**

A mechanic speaks the complaint in Hinglish and enters (or scans) the fault codes.
MechMind ranks likely causes with *calibrated* confidence, recommends the next test
that narrows things down fastest per rupee and minute, records what the mechanic
actually found, and turns the confirmed fix into an itemised estimate the customer
approves and pays for over a WhatsApp link — no app install.

Every confirmed fix becomes a labelled example. That data does not exist publicly
for Indian vehicles; MechMind is built to create it.

> **No real garages yet.** Garage research and pilots are simulated, and labelled that way
> ([results](research/simulated/RESULTS.md)). Whether mechanics want this is untested.

> Working name. "Mech-Mind Robotics" is an unrelated company with a near-identical
> name — check domain/trademark before any public launch.

## Why this exists

| Problem (field evidence) | MechMind answer |
|---|---|
| Diagnosis relies on technician memory; BS4 → BS6.2, E20, CNG, EV all in one bay | Guided, test-first differential with next-best-test |
| Verbal single-figure estimates → customer "trust deficit" | Diagnosis → itemised estimate → plain-language explainer |
| Garages buy software then barely use it | Voice-first, offline job card, WhatsApp-native customer flow |
| No public accuracy evidence from any vendor | **MechBench-IN**: public benchmark, baselines, calibration |

## Three roles, one loop

```
Mechanic (Expo app)        Owner (web console)        Customer (WhatsApp link)
  complaint + DTCs   ──►     estimate from fix   ──►    explainer, approve, UPI
  tests + confirmed fix      bays, dashboard            no login, no install
            │
            ▼
     verified sessions ──► priors update ──► MechBench-IN (public eval + Virtual Car)
```

## Repo layout

```
apps/mobile        Expo / React Native mechanic app (Android first)
apps/web           React: owner console, customer explainer, MechBench-IN site, Virtual Car
services/core-api  FastAPI: tenants, auth, jobs, estimates, payments, audit
services/diag      FastAPI: diagnostic engine, retrieval, LLM, safety filters
eval/              Evaluation harness, simulator, gold sets, CI suites
data/              Ingestion: OBDex, NHTSA complaints/recalls/TSB summaries
infra/             docker-compose, env templates, deploy config
research/simulated/ Simulated garages, interviews and results
docs/              Design, architecture, plan, ADRs
```

## Docs

| Doc | What's in it |
|---|---|
| [docs/DESIGN.md](docs/DESIGN.md) | Product design: users, flows, screens, UX principles |
| [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) | System design, data model, diagnostic engine, sequences |
| [docs/TECHSTACK.md](docs/TECHSTACK.md) | Every technology choice and why |
| [docs/PLANNING.md](docs/PLANNING.md) | 24-week phased plan, roles, milestones, risks |
| [docs/DATA.md](docs/DATA.md) | Data sources, licences, ingestion, what we must not use |
| [docs/EVALUATION.md](docs/EVALUATION.md) | MechBench-IN: gold sets, metrics, baselines, CI |
| [docs/SAFETY.md](docs/SAFETY.md) | Safety tripwires, escalation, privacy (DPDP) |
| [docs/FIREBASE_SETUP.md](docs/FIREBASE_SETUP.md) | Phone login setup, staying free, checklist before turning on real SMS |
| [docs/API.md](docs/API.md) | REST contracts between apps and services |
| [docs/FIELD_RESEARCH.md](docs/FIELD_RESEARCH.md) | Garage interview script + Week 1–3 validation tests |
| [docs/adr/](docs/adr/) | Architecture decision records |
| [CONTRIBUTING.md](CONTRIBUTING.md) | Branching, commits, reviews, definition of done |

## Quick start (once services exist)

```bash
cp infra/.env.example infra/.env
docker compose -f infra/docker-compose.yml up -d    # postgres+pgvector, core-api, diag, langfuse
cd apps/web && pnpm i && pnpm dev
cd apps/mobile && pnpm i && pnpm expo start
```

## Status

Phase 0 — simulated research and data foundations. See [PLANNING.md](docs/PLANNING.md).
