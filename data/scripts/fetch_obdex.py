"""Download the pinned OBDex commit and verify it against data/checksums/obdex.json.

Writes data/sources/obdex/<commit>/ (gitignored) with data/generic/*.yaml and LICENSE-DATA.

    uv run --project services/diag python data/scripts/fetch_obdex.py
"""

from __future__ import annotations

import argparse
import hashlib
import io
import json
import sys
import tarfile
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
LOCK = ROOT / "data" / "checksums" / "obdex.json"
SOURCES = ROOT / "data" / "sources" / "obdex"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--force", action="store_true", help="re-download even if present")
    parser.add_argument(
        "--tarball", type=Path, help="use a local GitHub tar.gz of the pinned commit instead"
    )
    args = parser.parse_args(argv)

    lock = json.loads(LOCK.read_text())
    commit: str = lock["commit"]
    expected: dict[str, str] = lock["files"]
    dest = SOURCES / commit

    if dest.exists() and not args.force and _verify(dest, expected, quiet=True):
        print(f"OBDex {commit[:7]} already present and verified at {dest}")
        return 0

    if args.tarball:
        blob = args.tarball.read_bytes()
    else:
        url = f"https://codeload.github.com/{lock['repo']}/tar.gz/{commit}"
        print(f"downloading {url}")
        with urllib.request.urlopen(url, timeout=120) as resp:
            blob = resp.read()

    dest.mkdir(parents=True, exist_ok=True)
    with tarfile.open(fileobj=io.BytesIO(blob), mode="r:gz") as tar:
        for member in tar.getmembers():
            # Strip the "<repo>-<commit>/" prefix and keep only the files we pinned.
            rel = member.name.split("/", 1)[1] if "/" in member.name else ""
            if rel not in expected or not member.isfile():
                continue
            src = tar.extractfile(member)
            assert src is not None
            out = dest / rel
            out.parent.mkdir(parents=True, exist_ok=True)
            out.write_bytes(src.read())

    if not _verify(dest, expected, quiet=False):
        return 1
    print(f"OBDex {commit[:7]}: {len(expected)} files verified at {dest}")
    return 0


def _verify(dest: Path, expected: dict[str, str], *, quiet: bool) -> bool:
    ok = True
    for rel, digest in expected.items():
        path = dest / rel
        if not path.is_file():
            ok = False
            if not quiet:
                print(f"MISSING {rel}", file=sys.stderr)
            continue
        actual = hashlib.sha256(path.read_bytes()).hexdigest()
        if actual != digest:
            ok = False
            if not quiet:
                print(f"CHECKSUM MISMATCH {rel}: {actual} != {digest}", file=sys.stderr)
    return ok


if __name__ == "__main__":
    sys.exit(main())
