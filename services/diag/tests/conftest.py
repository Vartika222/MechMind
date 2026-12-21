"""Shared fixtures. DB tests use TEST_DATABASE_URL if set, else Testcontainers, else skip."""

from __future__ import annotations

import os
from collections.abc import Iterator

import pytest


def _docker_available() -> bool:
    try:
        import docker

        docker.from_env().ping()
        return True
    except Exception:
        return False


@pytest.fixture(scope="session")
def pg_url() -> Iterator[str]:
    """A libpq URL (postgresql://...) to an empty database the tests may wipe."""
    env = os.environ.get("TEST_DATABASE_URL")
    if env:
        yield env
        return
    if not _docker_available():
        pytest.skip("needs Docker or TEST_DATABASE_URL")
    from testcontainers.postgres import PostgresContainer

    with PostgresContainer("pgvector/pgvector:pg16", driver=None) as pg:
        yield pg.get_connection_url()
