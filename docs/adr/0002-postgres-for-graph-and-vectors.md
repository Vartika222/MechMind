# ADR 0002 — Postgres for app data, graph edges and vectors

**Status:** Accepted · **Date:** 2026-11-30

## Context
The fault graph is small (thousands of nodes/edges) and queried with simple joins. Retrieval corpus is tens of thousands of chunks. A separate graph DB and vector DB add ops cost and don't add new portfolio signal (a graph DB is already demonstrated elsewhere).

## Decision
One PostgreSQL 16 instance with three schemas: `app` (business), `kg` (edge tables), `rag` (chunks + `tsvector` + `pgvector`).

## Consequences
+ One backup, one migration tool (Alembic for app, owned by core-api; Alembic or SQL scripts for kg/rag owned by diag)
+ Hybrid search via FTS + pgvector in one query
− Revisit if graph traversal depth or corpus size grows by 10×
