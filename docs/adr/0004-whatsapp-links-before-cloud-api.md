# ADR 0004 — wa.me share links in v1; WhatsApp Cloud API later

**Status:** Accepted · **Date:** 2026-11-30

## Context
WhatsApp is how garages talk to customers. The Cloud API needs business verification, template approval and per-conversation fees; a student team hasn't validated that cost.

## Decision
v1: owner taps "Send", app opens `https://wa.me/?text=<message + signed link>` on the owner's phone; customer opens a no-login web page. v2: evaluate Cloud API for a mechanic voice-note bot and automated status updates.

## Consequences
+ Zero approval or cost; owner stays in control of the customer relationship
+ No customer phone numbers stored server-side
− No delivery receipts; we only see link opens
