-- Flyway baseline for the app schema (owned by core-api).
-- Tables from docs/ARCHITECTURE.md §4 arrive in later migrations (W2: tenancy, users, jobs).
CREATE TABLE IF NOT EXISTS app.schema_info (
    key   text PRIMARY KEY,
    value text NOT NULL
);

INSERT INTO app.schema_info (key, value) VALUES ('baseline', 'v1')
ON CONFLICT (key) DO NOTHING;
