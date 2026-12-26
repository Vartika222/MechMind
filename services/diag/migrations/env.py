"""Alembic environment for the `kg` schema (owned by diag and the data loaders, ADR 0002)."""

from alembic import context
from sqlalchemy import create_engine, text

from app.config import get_settings

KG_SCHEMA = "kg"
config = context.config


def _url() -> str:
    # Tests pass a URL through the Alembic config; otherwise read DATABASE_URL.
    return config.get_main_option("sqlalchemy.url") or get_settings().sqlalchemy_url


def run_migrations_offline() -> None:
    context.configure(url=_url(), version_table_schema=KG_SCHEMA, literal_binds=True)
    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online() -> None:
    engine = create_engine(_url())
    with engine.connect() as conn:
        conn.execute(text(f"CREATE SCHEMA IF NOT EXISTS {KG_SCHEMA}"))
        conn.commit()
        context.configure(connection=conn, version_table_schema=KG_SCHEMA)
        with context.begin_transaction():
            context.run_migrations()


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
