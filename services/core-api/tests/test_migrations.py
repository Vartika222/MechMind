"""Runs Alembic against real pgvector Postgres. Skipped when Docker isn't available; runs in CI."""

from collections.abc import Iterator
from pathlib import Path

import pytest
from alembic import command
from alembic.config import Config
from sqlalchemy import create_engine, text

ROOT = Path(__file__).resolve().parents[1]


def _docker_available() -> bool:
    try:
        import docker

        docker.from_env().ping()
        return True
    except Exception:
        return False


pytestmark = pytest.mark.skipif(not _docker_available(), reason="Docker not available")


@pytest.fixture(scope="module")
def db_url() -> Iterator[str]:
    from testcontainers.postgres import PostgresContainer

    with PostgresContainer("pgvector/pgvector:pg16", driver="psycopg") as pg:
        yield pg.get_connection_url()


def test_baseline_upgrade_and_downgrade(db_url: str) -> None:
    cfg = Config(str(ROOT / "alembic.ini"))
    cfg.set_main_option("sqlalchemy.url", db_url)

    command.upgrade(cfg, "head")
    engine = create_engine(db_url)
    with engine.connect() as conn:
        value = conn.execute(
            text("SELECT value FROM app.schema_info WHERE key = 'baseline'")
        ).scalar_one()
    assert value == "v1"

    command.downgrade(cfg, "base")
    with engine.connect() as conn:
        exists = conn.execute(text("SELECT to_regclass('app.schema_info')")).scalar()
    assert exists is None
