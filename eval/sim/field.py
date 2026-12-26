"""Simulated version of the Week 2-3 field tests and the Phase 3 pilot.

SIMULATED: how often mechanics report fixes and owners forward explainers is a guess
in research/simulated/garages.yaml, so those pass rates only repeat the guess. What
this does tell us is whether each test is big enough to give a trustworthy answer.
See research/simulated/RESULTS.md.

    uv run --project services/diag python eval/sim/field.py
"""

from __future__ import annotations

import random
from collections import Counter
from math import comb
from pathlib import Path
from statistics import median
from typing import Any

import yaml

ROOT = Path(__file__).resolve().parents[2]
GARAGES = ROOT / "research" / "simulated" / "garages.yaml"
CASES = ROOT / "eval" / "cases" / "l2-sim"

SEED = 20261226
RUNS = 5000
SCENARIOS = ("pessimistic", "base", "optimistic")
WORKDAYS_PER_WEEK = 6
OPEN_MINUTES = 10 * 60
CARD_MINUTES = (4, 10)  # guess: time for a teammate to make one card by hand


def load_garages(path: Path = GARAGES) -> list[dict[str, Any]]:
    return list(yaml.safe_load(path.read_text(encoding="utf-8")))


def load_cases(path: Path = CASES) -> list[dict[str, Any]]:
    return [yaml.safe_load(p.read_text(encoding="utf-8")) for p in sorted(path.glob("*.yaml"))]


def p_at_least(k: int, n: int, p: float) -> float:
    """Exact chance of k or more successes in n tries."""
    return sum(comb(n, i) * p**i * (1 - p) ** (n - i) for i in range(k, n + 1))


def poisson(rng: random.Random, mean: float) -> int:
    """Count arrivals in one unit of time by adding up exponential gaps."""
    count, t = 0, rng.expovariate(mean)
    while t < 1:
        count += 1
        t += rng.expovariate(mean)
    return count


def diagnostic_jobs(rng: random.Random, garage: dict[str, Any], days: int) -> int:
    return poisson(rng, garage["jobs_per_day"] * garage["diagnostic_share"] * days)


def spread(values: list[int]) -> str:
    v = sorted(values)
    return f"{median(v):.0f} ({v[len(v) // 20]} to {v[-len(v) // 20]})"


def wizard_b(rng: random.Random, pilots: list[dict[str, Any]], s: int) -> tuple[list[int], float]:
    """One week at the pilot garages. Pass = at least half of diagnostic jobs confirmed."""
    totals, passes = [], 0
    for _ in range(RUNS):
        total = confirmed = 0
        for g in pilots:
            n = diagnostic_jobs(rng, g, WORKDAYS_PER_WEEK)
            total += n
            confirmed += sum(rng.random() < g["reports_fix"][s] for _ in range(n))
        totals.append(total)
        passes += total > 0 and confirmed / total >= 0.5
    return totals, passes / RUNS


def reply_within(rng: random.Random, per_day: float, on_call: int, limit: int = 10) -> float:
    """Share of cards sent within `limit` minutes by one teammate, on call from opening."""
    hit = seen = 0
    for _ in range(RUNS):
        free = 0.0
        arrivals = sorted(rng.uniform(0, OPEN_MINUTES) for _ in range(poisson(rng, per_day)))
        for t in arrivals:
            seen += 1
            if t > on_call:
                continue
            free = max(free, t) + rng.uniform(*CARD_MINUTES)
            hit += free - t <= limit
    return hit / seen


def wizard_c(rng: random.Random, pilots: list[dict[str, Any]], s: int) -> float:
    """Ten explainers shared round-robin. Pass = owners forward at least six."""
    passes = 0
    for _ in range(RUNS):
        sent = sum(
            rng.random() < pilots[i % len(pilots)]["forwards_explainer"][s] for i in range(10)
        )
        passes += sent >= 6
    return passes / RUNS


def cohen_kappa(a: list[str], b: list[str]) -> float:
    n = len(a)
    observed = sum(x == y for x, y in zip(a, b, strict=True)) / n
    ca, cb = Counter(a), Counter(b)
    expected = sum(ca[k] * cb[k] for k in ca) / n**2
    return 1.0 if expected == 1 else (observed - expected) / (1 - expected)


def label(rng: random.Random, case: dict[str, Any], skill: float) -> str:
    """A simulated labeller: right with chance `skill`, else a confusable fault."""
    if rng.random() < skill:
        return str(case["hidden_fault"])
    return str(rng.choice(case["confusable_with"]))


def kappas(rng: random.Random, cases: list[dict[str, Any]], skill: float) -> list[float]:
    return sorted(
        cohen_kappa([label(rng, c, skill) for c in cases], [label(rng, c, skill) for c in cases])
        for _ in range(RUNS)
    )


def main() -> None:
    rng = random.Random(SEED)
    garages, cases = load_garages(), load_cases()
    pilots = [g for g in garages if g["pilot"] == "agreed"]
    print(f"SIMULATED  seed={SEED} runs={RUNS} pilots={[g['id'] for g in pilots]}")

    print("\nWizard-of-Oz B: one week, 3 garages, pass at >= 50% confirmed")
    for s, name in enumerate(SCENARIOS):
        totals, p = wizard_b(rng, pilots, s)
        print(f"  {name:<12} diagnostic jobs {spread(totals):<16} passes {p:.0%} of runs")
    n = round(median(totals))
    print(f"  chance of passing with {n} jobs (or 100), by the true rate:")
    for true in (0.35, 0.4, 0.5, 0.6, 0.65):
        small, large = p_at_least((n + 1) // 2, n, true), p_at_least(50, 100, true)
        print(f"    true rate {true:.0%}: {small:.0%} ({large:.0%})")
    per_day = sum(g["jobs_per_day"] * g["diagnostic_share"] for g in pilots)
    for hours in (10, 5):
        share = reply_within(rng, per_day, hours * 60)
        print(f"  replies in 10 min, one teammate on call {hours} h of 10: {share:.0%}")

    print("\nWizard-of-Oz C: 10 explainers, pass at >= 6 forwarded")
    for s, name in enumerate(SCENARIOS):
        print(f"  {name:<12} passes {wizard_c(rng, pilots, s):.0%} of runs")
    for true in (0.4, 0.5, 0.6, 0.7):
        print(f"    true rate {true:.0%}: passes {p_at_least(6, 10, true):.0%}")

    print(f"\nLabel agreement on {len(cases)} cases, pass at kappa >= 0.6")
    for skill in (0.7, 0.75, 0.8, 0.85, 0.9):
        k = kappas(rng, cases, skill)
        lo, hi = k[RUNS // 20], k[-RUNS // 20]
        passed = sum(x >= 0.6 for x in k) / RUNS
        spread_k = f"{median(k):.2f} ({lo:.2f} to {hi:.2f})"
        print(f"  each right {skill:.0%}: kappa {spread_k}, passes {passed:.0%} of runs")

    print("\nPhase 3 pilot: 6 weeks, target 300 verified sessions")
    five = pilots + [g for g in garages if g["pilot"] == "maybe"][:2]
    for s, name in enumerate(SCENARIOS):
        jobs, verified = [], []
        for _ in range(RUNS):
            t = c = 0
            for g in five:
                n = diagnostic_jobs(rng, g, 6 * WORKDAYS_PER_WEEK)
                t += n
                c += sum(rng.random() < g["reports_fix"][s] for _ in range(n))
            jobs.append(t)
            verified.append(c)
        print(f"  {name:<12} diagnostic jobs {spread(jobs):<16} verified {spread(verified)}")


if __name__ == "__main__":
    main()
