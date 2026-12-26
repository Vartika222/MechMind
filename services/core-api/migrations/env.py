"""Alembic environment for the `app` schema (owned by core-api)."""

from alembic import context
from sqlalchemy import create_engine, text

from app.auth import models as _auth_models  # noqa: F401  registers tables on Base
from app.config import get_settings
from app.db import APP_SCHEMA, Base
from app.platform import rate_limit as _rate_limit  # noqa: F401

config = context.config
target_metadata = Base.metadata


def _url() -> str:
    # Tests pass a URL through the Alembic config; otherwise read DATABASE_URL.
    return config.get_main_option("sqlalchemy.url") or get_settings().sqlalchemy_url


def run_migrations_offline() -> None:
    context.configure(
        url=_url(),
        target_metadata=target_metadata,
        version_table_schema=APP_SCHEMA,
        include_schemas=True,
        literal_binds=True,
    )
    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online() -> None:
    engine = create_engine(_url())
    with engine.connect() as conn:
        conn.execute(text(f"CREATE SCHEMA IF NOT EXISTS {APP_SCHEMA}"))
        conn.commit()
        context.configure(
            connection=conn,
            target_metadata=target_metadata,
            version_table_schema=APP_SCHEMA,
            include_schemas=True,
        )
        with context.begin_transaction():
            context.run_migrations()


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
