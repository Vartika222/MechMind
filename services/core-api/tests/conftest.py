"""Shared fixtures. DB tests use TEST_DATABASE_URL if set, else Testcontainers, else skip."""

import os
from collections.abc import Callable, Iterator
from pathlib import Path

import pytest
from alembic import command
from alembic.config import Config
from fastapi.testclient import TestClient
from sqlalchemy import Engine, create_engine, text

from app.auth.firebase import GoogleKeys, get_google_keys
from app.config import Settings, get_settings
from app.db import get_engine
from app.main import app
from tests.firebase_tokens import PROJECT, jwks

ROOT = Path(__file__).resolve().parents[1]


def _docker_available() -> bool:
    try:
        import docker

        docker.from_env().ping()
        return True
    except Exception:
        return False


@pytest.fixture(scope="session")
def pg_url() -> Iterator[str]:
    """SQLAlchemy URL of a database the tests may wipe."""
    env = os.environ.get("TEST_DATABASE_URL")
    if env:
        yield Settings(database_url=env).sqlalchemy_url
        return
    if not _docker_available():
        pytest.skip("needs Docker or TEST_DATABASE_URL")
    from testcontainers.postgres import PostgresContainer

    with PostgresContainer("pgvector/pgvector:pg16", driver="psycopg") as pg:
        yield pg.get_connection_url()


def alembic_config(url: str) -> Config:
    cfg = Config(str(ROOT / "alembic.ini"))
    cfg.set_main_option("sqlalchemy.url", url)
    return cfg


@pytest.fixture
def engine(pg_url: str) -> Iterator[Engine]:
    """A migrated database with no users and no rate limit counters."""
    command.upgrade(alembic_config(pg_url), "head")
    engine = create_engine(pg_url)
    with engine.begin() as conn:
        conn.execute(text("TRUNCATE app.app_user, app.rate_limit"))
    yield engine
    engine.dispose()


ClientFactory = Callable[..., TestClient]


@pytest.fixture
def make_client(
    engine: Engine, pg_url: str, monkeypatch: pytest.MonkeyPatch
) -> Iterator[ClientFactory]:
    """TestClient factory. Keyword arguments become environment variables."""

    def make(**env: str) -> TestClient:
        defaults = {
            "DATABASE_URL": pg_url,
            "FIREBASE_PROJECT_ID": PROJECT,
            "JWT_SIGNING_KEY": "k" * 32,
        }
        for name, value in {**defaults, **env}.items():
            monkeypatch.setenv(name, value)
        get_settings.cache_clear()
        get_engine.cache_clear()
        keys = GoogleKeys(fetch=jwks)
        app.dependency_overrides[get_google_keys] = lambda: keys
        return TestClient(app)

    yield make
    app.dependency_overrides.clear()
    get_engine().dispose()
    get_settings.cache_clear()
    get_engine.cache_clear()
