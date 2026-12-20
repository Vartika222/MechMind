# services/diag — Diagnostic engine (FastAPI)

Init: `uv init && uv add fastapi uvicorn pydantic numpy psycopg[binary] pgvector sentence-transformers`; dev: ruff mypy pytest.
Layout: app/{api,engine(posterior.py, eig.py, safety.py),extract,retrieve,explain,adapters(llm,stt)}.
Engine math: ../../docs/ARCHITECTURE.md §3.
