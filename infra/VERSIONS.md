# Pinned versions

Recorded in Week 1 (TECHSTACK.md asks for this). Don't upgrade during the pilot.

| Component | Version | Where |
|---|---|---|
| Java | 21 (Temurin) | core-api toolchain, CI |
| Spring Boot | 3.5.16 | services/core-api/build.gradle.kts |
| springdoc-openapi | 2.8.17 | services/core-api/build.gradle.kts |
| Gradle wrapper | 8.14.3 | services/core-api/gradle/wrapper |
| Spotless | 8.12.0 (google-java-format) | services/core-api/build.gradle.kts |
| Python | 3.12 | services/diag/.python-version |
| FastAPI / Pydantic | see services/diag/uv.lock | services/diag |
| Postgres + pgvector | pgvector/pgvector:pg16 | infra/docker-compose.yml |
| Node | 22 | CI (web, mobile) |
| Expo SDK | not chosen yet | apps/mobile |
