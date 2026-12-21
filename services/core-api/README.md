# services/core-api — FastAPI / Python 3.12

Tenants, auth, jobs, estimates, payments, audit. Modules: ../../docs/ARCHITECTURE.md §2.1. Contracts: ../../docs/API.md.

```bash
uv sync
uv run ruff check . && uv run mypy . && uv run pytest    # what CI runs
uv run alembic upgrade head                              # needs Postgres from infra/docker-compose.yml
uv run uvicorn app.main:app --reload --port 8080
```

- `GET /v1/ping`; OpenAPI at `/openapi.json`, docs at `/docs`.
- SQLAlchemy 2 + Alembic. Migrations in `migrations/versions/` own the `app` schema only; the version table lives in `app.alembic_version`.
- Reads `DATABASE_URL` (plain `postgresql://` is fine, the psycopg driver is added for you).
- `tests/test_migrations.py` runs the migrations against pgvector Postgres with Testcontainers. It is skipped when Docker isn't available and runs in CI.
- Still to add: Firebase OTP verification (W1 spike), tenancy/users/jobs (W2).
