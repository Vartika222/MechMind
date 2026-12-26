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
| React Native Firebase | 26.4.2 (27.x needs Kotlin 2.4, Expo 58 builds with 2.2: [issue](https://github.com/invertase/react-native-firebase/issues/9418)) | apps/mobile/package.json |
| pnpm | 10.34.10 | apps/mobile `packageManager` |
