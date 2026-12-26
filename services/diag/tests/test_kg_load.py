"""Applies the kg migration and loads OBDex records into real Postgres."""

from __future__ import annotations

from collections.abc import Iterator
from pathlib import Path

import psycopg
import pytest
from alembic import command
from alembic.config import Config

from app.kg.load import load_obdex
from app.kg.obdex import parse_entry
from tests.test_obdex_parse import ENTRY

ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture()
def kg_conn(pg_url: str) -> Iterator[psycopg.Connection]:
    cfg = Config(str(ROOT / "alembic.ini"))
    cfg.set_main_option("sqlalchemy.url", pg_url.replace("postgresql://", "postgresql+psycopg://"))
    command.downgrade(cfg, "base")
    command.upgrade(cfg, "head")
    with psycopg.connect(pg_url) as conn:
        yield conn
    command.downgrade(cfg, "base")


def _count(conn: psycopg.Connection, table: str) -> int:
    row = conn.execute(f"SELECT count(*) FROM kg.{table}").fetchone()
    assert row is not None
    return int(row[0])


def test_load_is_idempotent_and_keeps_curated_edges(kg_conn: psycopg.Connection) -> None:
    records = [
        parse_entry(ENTRY),
        parse_entry({"code": "P0300", "category": "powertrain", "title": {"en": "Misfire"}}),
    ]
    first = load_obdex(kg_conn, records, "test-v1")
    assert first.counts == {
        "dtc": 2,
        "dtc_cause": 4,
        "dtc_component": 2,
        "dtc_related": 2,
        "dtc_symptom_text": 1,
    }

    # A curated engine edge, as W2 curation will add.
    with kg_conn.transaction():
        kg_conn.execute(
            "INSERT INTO kg.fault (id, name, system, base_prior, source)"
            " VALUES ('ignition_coil_cyl1', 'Ignition coil cyl 1', 'ignition', 0.01, 'team')"
        )
        kg_conn.execute(
            "INSERT INTO kg.fault_dtc (fault_id, dtc_code, p_given_fault, obdex_cause_id, source)"
            " VALUES ('ignition_coil_cyl1', 'P0301', 0.7, 'coil', 'team')"
        )

    second = load_obdex(kg_conn, records[:1], "test-v2")
    assert second.counts["dtc_cause"] == 4
    assert second.stale_codes == ["P0300"]  # gone from source, reported but kept
    assert _count(kg_conn, "dtc") == 2
    assert _count(kg_conn, "fault_dtc") == 1
    assert _count(kg_conn, "kg_version") == 2

    row = kg_conn.execute("SELECT source_version FROM kg.dtc WHERE code = 'P0301'").fetchone()
    assert row == ("test-v2",)
