# Simulated field research: results

> **SIMULATED.** No garage was visited and no mechanic was asked. See [README.md](README.md).

## Summary

- **Demand is still unknown.** Whether mechanics log fixes, and whether owners forward explainers, went into the simulation as guesses. The pass rates only repeat those guesses.
- **The planned tests were too small** to settle the question even with real garages.
- **The 300-session pilot target was out of reach** at the garage sizes we assumed.
- **The cases exposed gaps in our data**: cars with no fault code, and CNG.

## 1. Wizard-of-Oz B: do mechanics report the fix?

Three garages for one week give about 24 diagnostic jobs (17 to 33 in 90% of runs).

| Scenario (guessed) | Runs that pass at ≥ 50% confirmed |
|---|---|
| Pessimistic | 1% |
| Base | 60% |
| Optimistic | 100% |

The size problem does not depend on those guesses. With 24 jobs, a product whose true rate is only 40% still passes 21% of the time. With 100 jobs that falls to 3%.

One teammate on call all day answers 97% of messages within 10 minutes. On call for half the day, it is 48%. The limit is somebody being available, not the workload.

## 2. Wizard-of-Oz C: do owners forward explainers?

| Scenario (guessed) | Runs that pass at ≥ 6 of 10 |
|---|---|
| Pessimistic | 14% |
| Base | 73% |
| Optimistic | 100% |

Ten explainers is also too few: a true rate of 50% passes 38% of the time, and a true rate of 60% still fails 37% of the time. Customer opens and line approvals were not simulated, because that would only add more guesses.

## 3. Label agreement on 30 cases

Two simulated labellers each pick the right fault with a set chance, and otherwise a fault that is easily confused with it.

| Each labeller is right | Typical κ (90% of runs) | Runs that pass at κ ≥ 0.6 |
|---|---|---|
| 70% | 0.52 (0.39 to 0.66) | 19% |
| 80% | 0.66 (0.52 to 0.79) | 71% |
| 90% | 0.83 (0.69 to 0.93) | 100% |

So 30 cases can't separate a κ of 0.5 from one of 0.65. This is not a measured κ. **Never report it as one.**

## 4. The 30 cases against OBDex

OBDex's own order of causes is the floor the engine has to beat.

| | Cases with a fault code | All cases |
|---|---|---|
| Hidden fault ranked first | 13 of 21 | 13 of 30 |
| Hidden fault in the top 3 | 18 of 21 | 18 of 30 |

- Leaving out the 4 safety-critical cases, which must escalate instead, the top-3 figure is 16 of 26. That is the bar in the Week 3 gate.
- **9 of 30 cases have no fault code**, so OBDex offers nothing. The engine needs symptom links for these.
- The CNG reducer fault and the injector deposits after E20 are not in OBDex for those codes. Both are India-specific.
- An AI wrote these cases and leaned on common faults, so the 18 of 21 is probably flattering.

## 5. Phase 3 pilot

Five garages for six weeks give about 192 diagnostic jobs (170 to 215). Even if every one were confirmed, that is short of 300. In the base scenario about 93 are confirmed.

This rests on about 3 to 4 jobs per garage per day and a guessed 25 to 40% of them needing diagnosis. The first number is close to a public figure: Autorox reports [about 100,000 repair orders a month across 1,400 Indian workshops](https://www.autocarpro.in/feature/can-a-garage-earn-more-by-showing-you-the-bill-135892), about 2.7 per working day.

## 6. Design questions from the interviews

These are ideas to check, not findings.

1. Can a mechanic finish the whole flow with no fault code? (g04, g08)
2. Can a session stay open until tomorrow, when the scanner arrives? (g08)
3. Who can see a wrong diagnosis? A mechanic may refuse to log if it can be used against him. (g06)
4. Does the explainer make it easier for a customer to go elsewhere? (g03)
5. Is Hindi and English enough? (g07)
6. Can recording a result stay under a minute per job? (g05)

## What this can't tell us

Interviews written by a language model tend to lack concrete detail, blend many people into one voice and reflect whoever set them up ([Kapania et al., 2024](https://arxiv.org/abs/2409.19430)). Ours were written by an AI that had already read the MechMind plan, so agreement with the plan means nothing.

## Reproduce

```bash
uv run --project services/diag python data/scripts/fetch_obdex.py
uv run --project services/diag python eval/sim/field.py
uv run --project services/diag python eval/sim/obdex_baseline.py
```
