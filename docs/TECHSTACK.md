# MechMind — Tech Stack

Principle: each layer uses the tool that fits it *and* adds a skill the team's
portfolio doesn't already show. No technology for its own sake — no Kafka, no
Kubernetes, no microservice split in v1.

## Summary

| Layer | Choice | Why | Alternatives considered |
|---|---|---|---|
| Mechanic app | **Expo (React Native) + TypeScript** | One codebase, OTA updates, team already knows it | Flutter (new language), native Kotlin (Android-only) |
| Local storage | **expo-sqlite + Drizzle ORM** | Offline-first job card, typed queries | WatermelonDB (heavier), AsyncStorage (not relational) |
| BLE | **react-native-ble-plx** (dev build, not Expo Go) | BLE ELM327 adapters work on Android and iOS | Classic-BT libs (Android only; iOS can't use Classic BT clones) |
| Audio | **expo-audio** | Record m4a, upload later | — |
| i18n | **i18next** (`en`, `hi`) | Standard, works in RN and web | — |
| Web | **React 19 + Vite + TypeScript**, **TanStack Query/Router**, **Tailwind + shadcn/ui** | Fast, typed, team knows React | Next.js (SSR not needed; customer page is tiny static bundle) |
| Charts | **Recharts** / **Visx** for reliability diagram | Simple | D3 directly |
| Core API | **FastAPI, Python 3.12**, SQLAlchemy 2, Alembic, Pydantic v2 | One language with diag and eval; Pydantic models shared with contracts; Postgres transactions via SQLAlchemy (ADR 0005) | Spring Boot (dropped), Go |
| API spec | **FastAPI's built-in OpenAPI** → generate TS client (**openapi-typescript**) | One source of truth for contracts | Hand-written types |
| Diagnostic service | **Python 3.12, FastAPI, Pydantic v2, NumPy** | Math + LLM ecosystem | Merging into core-api (keeps ML deps out of the business API) |
| Graph | **Postgres edge tables** | Small graph (~10k faults/edges), joins are enough, one DB | Neo4j (already shown in another project; extra infra) |
| Vector search | **pgvector** + Postgres FTS | Hybrid search in one DB at this scale | Qdrant/Pinecone (extra infra) |
| Embeddings | **multilingual-e5-base** (local) or provider embeddings behind adapter | Hindi + English queries | — |
| Reranker | **bge-reranker-v2-m3** (local) or provider rerank API | Multilingual | — |
| LLM | **Provider-agnostic adapter** (Gemini / Claude / GPT); structured JSON output | Swap models, compare in eval | Fine-tuning (deferred) |
| STT | **Sarvam Saaras** (Hinglish, 22 Indic langs) behind adapter; **Whisper** baseline | Code-mixed speech | Google STT |
| Translation | **IndicTrans2 (distilled)** for v1.5 regional; LLM for hi/en in v1 | Open, 22 languages | — |
| Database | **PostgreSQL 16** (Cloud SQL / Neon) | Everything relational + vectors | — |
| Object storage | **GCS** (prod) / **MinIO** (local) | Photos, audio | S3 |
| Auth | **Firebase Auth phone OTP** → verified in core-api (PyJWT + Google's public keys, so no service account key to leak) | Phone-number users; free with test numbers, real SMS needs billing ([setup](FIREBASE_SETUP.md)) | MSG91 + custom OTP |
| Payments | **Razorpay** (test mode in v1): Payment Links / Orders + UPI, webhooks | Standard in India | Cashfree |
| Messaging | **wa.me share links** in v1; WhatsApp Cloud API in v2 | Zero approval/cost to start | Twilio WhatsApp |
| Eval | **pytest** harness + **promptfoo** for prompt regressions, custom metrics (Top-k, ECE, tests-to-dx) | Deterministic, CI-friendly | Ragas (use only its faithfulness idea) |
| LLM tracing | **Langfuse** (self-hosted) | Prompt versions, cost, traces | LangSmith |
| Observability | **OpenTelemetry** → Grafana Cloud free / GCP | Standard | — |
| Infra | **Docker Compose** local; **GCP Cloud Run + Cloud SQL**; web on **Cloudflare Pages/Vercel** | Cheap, scales to zero | Railway/Fly |
| Mobile delivery | **EAS Build** + Play internal testing track | Real installs on garage phones | APK sideloading |
| CI/CD | **GitHub Actions** (path-filtered per package) | Free for public repos | — |
| Monorepo | **pnpm workspaces** for JS/TS; **uv** for Python (core-api, diag, eval) | Simple, per-language native tools | Nx/Turborepo (optional later) |
| Quality | ESLint + Prettier, Ruff + mypy (Python), Testcontainers (Python), Playwright (web), Maestro (mobile E2E) | — | — |

## Licences to respect

| Dependency / data | Licence | Implication |
|---|---|---|
| python-OBD | GPL-2.0 | Only use in tooling scripts; mobile uses its own BLE code. If bundled, repo must be GPL-compatible |
| OBDex | CC0 data / MIT code | Free to use; attribute anyway |
| NHTSA data | US federal public data | Use; cite |
| Wikibooks | CC BY-SA | Attribution + share-alike for derived text |
| IndicTrans2 | MIT (check model card at download) | OK |
| iFixit | Terms prohibit AI training | **Do not ingest** |
| ALLDATA / Mitchell / OEM manuals | Proprietary | **Do not ingest** |

## Versions to pin at kickoff

Record exact versions in `infra/VERSIONS.md` during Week 1 (Expo SDK, FastAPI, SQLAlchemy, pgvector). Don't upgrade during the pilot phase.
