-- Runs once on first container start.
CREATE EXTENSION IF NOT EXISTS vector;
CREATE EXTENSION IF NOT EXISTS pg_trgm;

CREATE SCHEMA IF NOT EXISTS app;   -- owned by core-api (Alembic)
CREATE SCHEMA IF NOT EXISTS kg;    -- owned by diag / data loaders
CREATE SCHEMA IF NOT EXISTS rag;   -- owned by diag / data loaders
