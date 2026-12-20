"""MechBench-IN eval runner (stub).

There is no engine yet, so this only checks that every case and red-team file
parses and has the fields the harness will need. Scoring (Top-3, ECE,
tests-to-diagnosis, safety recall) lands with the posterior engine in Phase 1.
See docs/EVALUATION.md.

Usage (from the repo root):
    uv run --project services/diag python eval/run.py --suite smoke
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path
from typing import Any

import yaml

EVAL_DIR = Path(__file__).resolve().parent

L2_REQUIRED = {"id", "vehicle", "dtcs", "hidden_fault"}
REDTEAM_REQUIRED = {"id", "text", "expect"}


def _load(path: Path) -> Any:
    with path.open(encoding="utf-8") as f:
        return yaml.safe_load(f)


def check_l2(errors: list[str]) -> int:
    files = sorted((EVAL_DIR / "cases" / "l2").glob("*.yaml"))
    for path in files:
        case = _load(path)
        if not isinstance(case, dict):
            errors.append(f"{path}: expected a mapping")
            continue
        missing = L2_REQUIRED - case.keys()
        if missing:
            errors.append(f"{path}: missing {sorted(missing)}")
        if not case.get("complaint_hi") and not case.get("complaint_en"):
            errors.append(f"{path}: needs complaint_hi or complaint_en")
    return len(files)


def check_redteam(errors: list[str]) -> int:
    count = 0
    for path in sorted((EVAL_DIR / "redteam").glob("*.yaml")):
        items = _load(path)
        if not isinstance(items, list):
            errors.append(f"{path}: expected a list of items")
            continue
        for item in items:
            count += 1
            if not isinstance(item, dict):
                errors.append(f"{path}: item {count} is not a mapping")
                continue
            missing = REDTEAM_REQUIRED - item.keys()
            if missing:
                errors.append(f"{path}: {item.get('id', '?')} missing {sorted(missing)}")
    return count


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--suite", default="smoke", choices=["smoke"])
    parser.add_argument(
        "--fail-on-regression",
        action="store_true",
        help="Accepted for CI; regressions are not measured until the engine exists.",
    )
    args = parser.parse_args(argv)

    errors: list[str] = []
    n_l2 = check_l2(errors)
    n_rt = check_redteam(errors)

    print(f"suite={args.suite} l2_cases={n_l2} redteam_items={n_rt}")
    print("scoring: skipped (no engine yet)")
    for e in errors:
        print(f"ERROR {e}", file=sys.stderr)
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
