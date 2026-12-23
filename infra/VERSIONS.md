# Pinned versions

Recorded in Week 1 (TECHSTACK.md asks for this). Don't upgrade during the pilot.

| Component | Version | Where |
|---|---|---|
| Python | 3.12 | services/core-api and services/diag `.python-version` |
| FastAPI / Pydantic | see each service's uv.lock | services/core-api, services/diag |
| SQLAlchemy / Alembic | see services/core-api/uv.lock | services/core-api |
| Postgres + pgvector | pgvector/pgvector:pg16 | infra/docker-compose.yml |
| Node | 22 | CI (web, mobile) |
| Expo SDK / React Native | 58 / 0.88 | apps/mobile/package.json |
| React Native Firebase | 27.2.0 | apps/mobile/package.json |
| pnpm | 10.34.10 | apps/mobile `packageManager` |
