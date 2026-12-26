# services/diag — Diagnostic engine (FastAPI)

Layout (target): app/{api,engine(posterior.py, eig.py, safety.py),extract,retrieve,explain,adapters(llm,stt)}.
Engine math: ../../docs/ARCHITECTURE.md §3.

```bash
uv sync
uv run ruff check . && uv run mypy . && uv run pytest   # what CI runs
uv run uvicorn app.main:app --reload --port 8000
```

- `GET /v1/health` returns service version (`kg_version` is wired up with the engine).
- Alembic in `migrations/` owns the `kg` schema (version table `kg.alembic_version`): `uv run alembic upgrade head`.
- `app/kg/` parses OBDex and loads it; the CLI wrappers live in `../../data/scripts/`.
- DB tests use `TEST_DATABASE_URL` if set, otherwise Testcontainers, otherwise they skip.
- Add numpy, psycopg, pgvector, sentence-transformers when the engine and retrieval code need them, not before.
- The eval runner in `../../eval/run.py` runs with this project's environment: `uv run --project services/diag python eval/run.py --suite smoke`.
