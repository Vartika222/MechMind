"""How often OBDex's own cause order already contains the hidden fault.

This is the floor the diagnostic engine has to beat, and what a hand-made
differential card would show. Run data/scripts/fetch_obdex.py first.

    uv run --project services/diag python eval/sim/obdex_baseline.py
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import yaml

from app.kg.obdex import parse_dir

ROOT = Path(__file__).resolve().parents[2]
CASES = ROOT / "eval" / "cases" / "l2-sim"
LOCK = ROOT / "data" / "checksums" / "obdex.json"


def main() -> None:
    commit = json.loads(LOCK.read_text())["commit"]
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument(
        "--source-dir", type=Path, default=ROOT / "data" / "sources" / "obdex" / commit
    )
    args = parser.parse_args()
    records = {r.code: r for r in parse_dir(args.source_dir / "data" / "generic")}

    ranks: list[int | None] = []
    total = 0
    for path in sorted(CASES.glob("*.yaml")):
        case = yaml.safe_load(path.read_text(encoding="utf-8"))
        total += 1
        if not case["dtcs"]:
            continue
        causes = {c.cause_id: c.rank for c in records[case["dtcs"][0]].causes}
        cause = case["obdex_cause_id"]
        rank = causes[cause] if cause else None  # KeyError = wrong id in the case file
        ranks.append(rank)
        where = f"rank {rank}" if rank else "not listed"
        print(f"  {case['id']} {case['dtcs'][0]} {case['hidden_fault']}: {where}")

    print(f"SIMULATED cases: {total}, with a fault code: {len(ranks)}")
    for k in (1, 3):
        hits = sum(r is not None and r <= k for r in ranks)
        print(f"Top-{k}: {hits}/{len(ranks)} coded cases, {hits}/{total} of all cases")


if __name__ == "__main__":
    main()
