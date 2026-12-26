"""Runs Alembic against real Postgres (see conftest.pg_url)."""

from alembic import command
from alembic.autogenerate import compare_metadata
from alembic.migration import MigrationContext
from sqlalchemy import create_engine, text

from app.db import Base
from tests.conftest import alembic_config


def test_upgrade_matches_models_and_downgrades(pg_url: str) -> None:
    cfg = alembic_config(pg_url)
    command.upgrade(cfg, "head")
    engine = create_engine(pg_url)
    with engine.connect() as conn:
        context = MigrationContext.configure(
            conn,
            opts={
                "include_schemas": True,
                # Only tables that have a model. schema_info and alembic_version don't.
                "include_name": lambda name, kind, parents: (
                    kind != "table"
                    or parents["schema_qualified_table_name"] in Base.metadata.tables
                ),
            },
        )
        assert compare_metadata(context, Base.metadata) == []
        value = conn.execute(
            text("SELECT value FROM app.schema_info WHERE key = 'baseline'")
        ).scalar_one()
    assert value == "v1"

    command.downgrade(cfg, "base")
    with engine.connect() as conn:
        left = conn.execute(
            text("SELECT count(*) FROM information_schema.tables WHERE table_schema = 'app'")
        ).scalar_one()
    engine.dispose()
    assert left == 1  # only alembic_version
