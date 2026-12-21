"""Turn OBDex YAML entries (CC0, github.com/foerbsnavi/OBDex) into kg rows.

Pure functions only; no database access. See app/kg/load.py for writing.
"""

from __future__ import annotations

from collections.abc import Iterable, Iterator
from dataclasses import dataclass, field
from datetime import date
from pathlib import Path
from typing import Any

import yaml

try:  # libyaml is ~10x faster on the 30 MB of OBDex YAML
    from yaml import CSafeLoader as _Loader
except ImportError:  # pragma: no cover
    from yaml import SafeLoader as _Loader  # type: ignore[assignment]

# SAE J2012 subgroups for generic P0 codes, keyed by the hundreds digit.
_P0_SYSTEMS = {
    "0": "fuel_air",
    "1": "fuel_air",
    "2": "fuel_air",
    "3": "ignition",
    "4": "emissions",
    "5": "idle_speed",
    "6": "ecm_io",
    "7": "transmission",
    "8": "transmission",
    "9": "transmission",
    "A": "hybrid",
}
_CATEGORY_SYSTEMS = {
    "powertrain": "powertrain",
    "body": "body",
    "chassis": "chassis",
    "network": "network",
}


def system_for(code: str, category: str) -> str:
    """Coarse system for a DTC. P0 codes get their J2012 subgroup, others their category."""
    if code.startswith("P0"):
        return _P0_SYSTEMS.get(code[2], "powertrain")
    return _CATEGORY_SYSTEMS[category]


@dataclass(frozen=True)
class Cause:
    cause_id: str
    rank: int
    likelihood: str
    label_en: str


@dataclass(frozen=True)
class DtcRecord:
    code: str
    category: str
    system: str
    title_en: str
    description_en: str | None
    mil: bool | None
    emissions_relevant: bool | None
    drive_cycle_required: bool | None
    limp_mode_possible: bool | None
    repair_difficulty: str | None
    diy_possible: bool | None
    est_hours_min: float | None
    est_hours_max: float | None
    reviewed: date | None
    causes: tuple[Cause, ...] = field(default_factory=tuple)
    components: tuple[str, ...] = field(default_factory=tuple)
    related: tuple[str, ...] = field(default_factory=tuple)
    symptoms_en: tuple[str, ...] = field(default_factory=tuple)


_LIKELIHOOD_ORDER = {"high": 0, "medium": 1, "low": 2}


def _range(value: Any) -> tuple[float | None, float | None]:
    if isinstance(value, list) and len(value) == 2:
        return float(value[0]), float(value[1])
    return None, None


def _date(value: Any) -> date | None:
    if isinstance(value, date):
        return value
    if isinstance(value, str):
        return date.fromisoformat(value)
    return None


def parse_entry(entry: dict[str, Any]) -> DtcRecord:
    code = str(entry["code"]).upper()
    category = str(entry["category"])
    flags = entry.get("flags") or {}
    repair = entry.get("repair") or {}
    hours_min, hours_max = _range(repair.get("estimated_hours"))

    raw_causes = entry.get("common_causes") or []
    # Stable rank: by OBDex likelihood, then by the order OBDex lists them.
    ordered = sorted(
        enumerate(raw_causes), key=lambda ic: (_LIKELIHOOD_ORDER[ic[1]["likelihood"]], ic[0])
    )
    seen: set[str] = set()
    causes: list[Cause] = []
    for _, c in ordered:
        if c["id"] in seen:  # guard against duplicate ids within one code
            continue
        seen.add(c["id"])
        causes.append(
            Cause(
                cause_id=c["id"],
                rank=len(causes) + 1,
                likelihood=c["likelihood"],
                label_en=c["label"]["en"],
            )
        )

    return DtcRecord(
        code=code,
        category=category,
        system=system_for(code, category),
        title_en=entry["title"]["en"],
        description_en=(entry.get("description") or {}).get("en"),
        mil=flags.get("mil"),
        emissions_relevant=flags.get("emissions_relevant"),
        drive_cycle_required=flags.get("drive_cycle_required"),
        limp_mode_possible=flags.get("limp_mode_possible"),
        repair_difficulty=repair.get("difficulty"),
        diy_possible=repair.get("diy_possible"),
        est_hours_min=hours_min,
        est_hours_max=hours_max,
        reviewed=_date(entry.get("reviewed")),
        causes=tuple(causes),
        components=tuple(dict.fromkeys(entry.get("affected_components") or [])),
        related=tuple(dict.fromkeys(str(r).upper() for r in entry.get("related_codes") or [])),
        symptoms_en=tuple(s["en"] for s in entry.get("symptoms") or [] if s.get("en")),
    )


def read_yaml_files(paths: Iterable[Path]) -> Iterator[dict[str, Any]]:
    for path in paths:
        with path.open(encoding="utf-8") as f:
            data = yaml.load(f, Loader=_Loader)
        if not isinstance(data, list):
            raise ValueError(f"{path}: expected a list of DTC entries")
        yield from data


def parse_dir(generic_dir: Path) -> list[DtcRecord]:
    """Parse every data/generic/*.yaml file from an OBDex checkout. Rejects duplicate codes."""
    files = sorted(generic_dir.glob("*.yaml"))
    if not files:
        raise FileNotFoundError(f"no OBDex YAML files in {generic_dir}")
    records: dict[str, DtcRecord] = {}
    for entry in read_yaml_files(files):
        rec = parse_entry(entry)
        if rec.code in records:
            raise ValueError(f"duplicate DTC {rec.code} in OBDex data")
        records[rec.code] = rec
    return [records[k] for k in sorted(records)]
