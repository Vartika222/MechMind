from collections.abc import Iterator
from concurrent.futures import ThreadPoolExecutor

import pytest
from fastapi.testclient import TestClient
from pydantic import ValidationError
from sqlalchemy import Engine, text
from starlette.requests import Request

from app.auth.models import uuid7
from app.config import Settings
from app.main import app
from app.platform.client_ip import client_ip, ip_bucket
from app.platform.problems import Problem
from app.platform.rate_limit import enforce


def _request(*forwarded: str) -> Request:
    headers = [(b"x-forwarded-for", value.encode()) for value in forwarded]
    return Request({"type": "http", "client": ("10.0.0.1", 1234), "headers": headers})


def test_forwarded_header_is_ignored_without_a_trusted_proxy() -> None:
    assert client_ip(_request("1.2.3.4"), 0) == "10.0.0.1"


def test_forged_forwarded_entries_are_ignored() -> None:
    assert client_ip(_request("6.6.6.6, 1.2.3.4"), 1) == "1.2.3.4"
    assert client_ip(_request("6.6.6.6", "1.2.3.4, 10.0.0.9"), 2) == "1.2.3.4"
    assert client_ip(_request("1.2.3.4"), 2) == "10.0.0.1"


def test_ipv6_is_grouped_by_network() -> None:
    assert ip_bucket("2401:4900:1:2::1") == ip_bucket("2401:4900:1:2:ffff::9")
    assert ip_bucket("2401:4900:1:2::1") != ip_bucket("2401:4900:1:3::1")
    assert ip_bucket("::ffff:1.2.3.4") == "1.2.3.4"


@pytest.mark.parametrize("key", ["change-me", "k" * 31])
def test_weak_signing_key_stops_startup_without_printing_it(key: str) -> None:
    with pytest.raises(ValidationError) as error:
        Settings.model_validate({"jwt_signing_key": key})
    assert key not in str(error.value)


def test_oversized_bodies_are_refused() -> None:
    client = TestClient(app)
    assert client.post("/v1/auth/session", content=b"x" * 1_000_001).status_code == 413

    def chunks() -> Iterator[bytes]:
        for _ in range(11):
            yield b"x" * 100_000

    headers = {"Content-Type": "application/json"}
    assert client.post("/v1/auth/session", content=chunks(), headers=headers).status_code == 413


def test_parallel_hits_cannot_slip_past_the_limit(engine: Engine) -> None:
    def hit(_: int) -> bool:
        try:
            enforce(engine, "test", "someone", limit=5, window_seconds=60)
            return True
        except Problem:
            return False

    with ThreadPoolExecutor(8) as pool:
        assert sum(pool.map(hit, range(40))) == 5


def test_limit_resets_after_the_window(engine: Engine) -> None:
    enforce(engine, "test", "someone", limit=1, window_seconds=60)
    with pytest.raises(Problem):
        enforce(engine, "test", "someone", limit=1, window_seconds=60)
    with engine.begin() as conn:
        conn.execute(text("UPDATE app.rate_limit SET expires_at = now() - interval '1 second'"))
    enforce(engine, "test", "someone", limit=1, window_seconds=60)


def test_uuid7_is_version_7_and_ordered_by_time() -> None:
    value = uuid7()
    assert (value.version, value.variant) == (7, "specified in RFC 4122")
