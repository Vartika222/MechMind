# ADR 0001 — Probabilities in a Bayesian engine; LLM for language only

**Status:** Accepted · **Date:** 2026-11-30

## Context
Ranked-cause lists from LLMs are now common in commercial tools. LLMs are measurably overconfident when asked to state confidence, and prompted LLMs underperformed supervised classifiers on NHTSA complaint categorisation. Small graph+LLM systems in the literature work best when the graph scores candidates and the LLM filters/explains.

## Decision
Ranking, confidence and next-test selection are computed by a naive-Bayes posterior over a fault graph with expected-information-gain test selection. The LLM only (a) maps free text to symptom IDs with constrained output, and (b) writes cited explanations.

## Consequences
+ Calibratable, auditable, reproducible (versioned KG + engine)
+ Clear evaluation story vs plain-LLM baseline
− Requires curating edge probabilities (mechanic elicitation, OBDex seeds)
− Single-fault and independence assumptions are documented limitations
