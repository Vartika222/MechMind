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
- Database tests use Testcontainers, or `TEST_DATABASE_URL` if set (**it gets wiped**). Without either they are skipped; CI runs them.
- Login: `POST /v1/auth/session` swaps a Firebase ID token for our access token. Off (503) until `FIREBASE_PROJECT_ID` and `JWT_SIGNING_KEY` are set. Setup: ../../docs/FIREBASE_SETUP.md.
- Non-public endpoints take `user: CurrentUser` (`app/auth/deps.py`), which also applies the per-user rate limit. Limits are settings in `app/config.py`.
- To lock someone out: `UPDATE app.app_user SET disabled_at = now() WHERE phone = '+91…'`. It applies to their next request.
- Still to add: tenancy and jobs (W2).
