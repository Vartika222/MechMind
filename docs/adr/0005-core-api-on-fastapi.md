# ADR 0005 — core-api on FastAPI instead of Spring Boot

**Status:** Accepted · **Date:** 2026-12-21 · Supersedes the language choice in ADR 0003

## Context
ADR 0003 put core-api on Spring Boot / Java 21 and diag on FastAPI. The team decided not to use Spring Boot. Options were FastAPI or Go.

## Decision
core-api is a FastAPI service on Python 3.12 with SQLAlchemy 2 and Alembic (migrations for the `app` schema). It stays a separate deployable from diag, so the business API keeps its own transactions and doesn't carry ML dependencies. Module boundaries from ARCHITECTURE.md §2.1 stay, as Python packages under `app/`.

Go was the other option. FastAPI won because diag, eval and data scripts are already Python: one language, one toolchain (uv, ruff, mypy, pytest), and Pydantic models shared between contracts and code.

## Consequences
+ One language and toolchain across backend, ML and eval; simpler CI
+ OpenAPI comes from FastAPI directly, so the TS client generation plan is unchanged
− Weaker compile-time guarantees than Java or Go; lean on mypy strict and tests for money and state-machine code
− Module boundaries are not enforced by the compiler; add an import-boundary check in CI when modules land
