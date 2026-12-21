"""Load the pinned OBDex data into the kg schema (idempotent).

Run fetch_obdex.py first and apply the kg migrations (services/diag: alembic upgrade head).

    DATABASE_URL=postgresql://mechmind:mechmind_dev@localhost:5432/mechmind \\
      uv run --project services/diag python data/scripts/load_obdex_to_kg.py
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import psycopg

from app.config import get_settings
from app.kg.load import load_obdex
from app.kg.obdex import parse_dir

ROOT = Path(__file__).resolve().parents[2]
LOCK = ROOT / "data" / "checksums" / "obdex.json"


def main(argv: list[str] | None = None) -> int:
    commit: str = json.loads(LOCK.read_text())["commit"]
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument(
        "--source-dir",
        type=Path,
        default=ROOT / "data" / "sources" / "obdex" / commit,
        help="OBDex checkout (default: the pinned commit fetched by fetch_obdex.py)",
    )
    parser.add_argument("--source-version", default=commit)
    parser.add_argument("--database-url", default=None, help="default: DATABASE_URL")
    args = parser.parse_args(argv)

    records = parse_dir(args.source_dir / "data" / "generic")
    print(f"parsed {len(records)} DTCs from {args.source_dir}")

    url = args.database_url or get_settings().psycopg_url
    with psycopg.connect(url) as conn:
        result = load_obdex(conn, records, args.source_version)

    print(f"kg_version {result.kg_version_id}: {json.dumps(result.counts)}")
    if result.stale_codes:
        print(
            f"warning: {len(result.stale_codes)} codes from an earlier load are not in this"
            f" OBDex version (kept): {', '.join(result.stale_codes[:20])}",
            file=sys.stderr,
        )
    return 0


if __name__ == "__main__":
    sys.exit(main())
