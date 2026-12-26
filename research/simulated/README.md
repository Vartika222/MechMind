# Simulated garages

> **Everything in this folder is SIMULATED.** On 2026-12-26 the team decided not to visit garages.
> An AI wrote the garages, the interviews and the cases, and guessed how people would behave.

| File | What it holds |
|---|---|
| [RESULTS.md](RESULTS.md) | What the simulation showed, and what it can't show |
| [garages.yaml](garages.yaml) | 8 garages with their guessed numbers. Three "agreed" to the pilot |
| [interviews/](interviews/) | The 12 questions from [FIELD_RESEARCH.md](../../docs/FIELD_RESEARCH.md), answered 8 times |
| [../../eval/cases/l2-sim/](../../eval/cases/l2-sim/) | 30 fault cases, kept apart from the gold set |
| [../../eval/sim/field.py](../../eval/sim/field.py) | Simulates both Wizard-of-Oz tests, label agreement and the pilot |
| [../../eval/sim/obdex_baseline.py](../../eval/sim/obdex_baseline.py) | Checks the 30 cases against OBDex's own cause order |

## Rules

- Write "simulated" next to any number from here: in the README, the demo, the write-up and résumé bullets.
- Never put a simulated case in `eval/cases/l2/`, list a reviewer on one, or use simulated fixes to update the engine's priors. The eval check in CI enforces the first two.
- Use it to find design problems and to test the software, not to claim that mechanics want the product.
- If a real mechanic ever answers these questions, save it in `research/interviews/`, not here.

It runs on a laptop in a few seconds, with no API keys and no cost.
