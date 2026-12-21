"""Write OBDex records into the kg schema. Idempotent: rerunning with the same data
leaves the same rows, and curated engine tables (fault, fault_dtc, ...) are never touched.
"""

from __future__ import annotations

import json
from dataclasses import dataclass

import psycopg

from app.kg.obdex import DtcRecord

SOURCE = "obdex"

_UPSERT_DTC = """
INSERT INTO kg.dtc (
    code, category, system, title_en, description_en, mil, emissions_relevant,
    drive_cycle_required, limp_mode_possible, repair_difficulty, diy_possible,
    est_hours_min, est_hours_max, reviewed, source, source_version
) VALUES (
    %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s
)
ON CONFLICT (code) DO UPDATE SET
    category = EXCLUDED.category,
    system = EXCLUDED.system,
    title_en = EXCLUDED.title_en,
    description_en = EXCLUDED.description_en,
    mil = EXCLUDED.mil,
    emissions_relevant = EXCLUDED.emissions_relevant,
    drive_cycle_required = EXCLUDED.drive_cycle_required,
    limp_mode_possible = EXCLUDED.limp_mode_possible,
    repair_difficulty = EXCLUDED.repair_difficulty,
    diy_possible = EXCLUDED.diy_possible,
    est_hours_min = EXCLUDED.est_hours_min,
    est_hours_max = EXCLUDED.est_hours_max,
    reviewed = EXCLUDED.reviewed,
    source = EXCLUDED.source,
    source_version = EXCLUDED.source_version
"""


@dataclass(frozen=True)
class LoadResult:
    kg_version_id: int
    counts: dict[str, int]
    stale_codes: list[str]


def load_obdex(
    conn: psycopg.Connection, records: list[DtcRecord], source_version: str
) -> LoadResult:
    """Load records in one transaction and record a kg_version row."""
    with conn.transaction(), conn.cursor() as cur:
        cur.executemany(
            _UPSERT_DTC,
            [
                (
                    r.code,
                    r.category,
                    r.system,
                    r.title_en,
                    r.description_en,
                    r.mil,
                    r.emissions_relevant,
                    r.drive_cycle_required,
                    r.limp_mode_possible,
                    r.repair_difficulty,
                    r.diy_possible,
                    r.est_hours_min,
                    r.est_hours_max,
                    r.reviewed,
                    SOURCE,
                    source_version,
                )
                for r in records
            ],
        )

        # Child tables are OBDex-only, so replace them wholesale.
        for table in ("dtc_cause", "dtc_component", "dtc_related", "dtc_symptom_text"):
            cur.execute(f"DELETE FROM kg.{table}")

        with cur.copy(
            "COPY kg.dtc_cause (dtc_code, cause_id, rank, likelihood, label_en, source,"
            " source_version) FROM STDIN"
        ) as cp:
            for r in records:
                for c in r.causes:
                    cp.write_row(
                        (
                            r.code,
                            c.cause_id,
                            c.rank,
                            c.likelihood,
                            c.label_en,
                            SOURCE,
                            source_version,
                        )
                    )
        with cur.copy("COPY kg.dtc_component (dtc_code, component_id) FROM STDIN") as cp:
            for r in records:
                for comp in r.components:
                    cp.write_row((r.code, comp))
        with cur.copy("COPY kg.dtc_related (dtc_code, related_code) FROM STDIN") as cp:
            for r in records:
                for rel in r.related:
                    if rel != r.code:
                        cp.write_row((r.code, rel))
        with cur.copy("COPY kg.dtc_symptom_text (dtc_code, ord, text_en) FROM STDIN") as cp:
            for r in records:
                for i, s in enumerate(r.symptoms_en, start=1):
                    cp.write_row((r.code, i, s))

        # Codes from an older OBDex load that are gone now. Reported, not deleted,
        # because curated fault_dtc edges may still point at them.
        cur.execute(
            "SELECT code FROM kg.dtc WHERE source = %s AND code <> ALL(%s) ORDER BY code",
            (SOURCE, [r.code for r in records]),
        )
        stale = [row[0] for row in cur.fetchall()]

        counts: dict[str, int] = {}
        for table in ("dtc", "dtc_cause", "dtc_component", "dtc_related", "dtc_symptom_text"):
            cur.execute(f"SELECT count(*) FROM kg.{table}")
            row = cur.fetchone()
            counts[table] = int(row[0]) if row else 0

        cur.execute(
            "INSERT INTO kg.kg_version (source, source_version, row_counts, note)"
            " VALUES (%s, %s, %s, %s) RETURNING id",
            (SOURCE, source_version, json.dumps(counts), "OBDex generic DTC load"),
        )
        row = cur.fetchone()
        assert row is not None
        return LoadResult(kg_version_id=int(row[0]), counts=counts, stale_codes=stale)
