# ADR 0003 — Spring Boot modular monolith + one Python service

**Status:** Superseded in part by [ADR 0005](0005-core-api-on-fastapi.md) (core-api language) · **Date:** 2026-11-30

## Context
Business logic (tenancy, jobs, estimates, payments, audit) needs strong transactions. Diagnostic reasoning needs the Python ML ecosystem. Distributed-systems depth is already shown in another project; splitting into many services would add cost without new signal.

## Decision
Two deployables: `core-api` (Spring Boot, modules as packages with enforced boundaries via ArchUnit) and `diag` (FastAPI, stateless). core-api owns all writes to business tables; diag reads `kg`/`rag` only.

## Consequences
+ Simple deploys, easy local dev
+ Clear contract boundary for testing and eval
− diag latency is on the request path; set timeouts + fallback message
