import time

import jwt
from sqlalchemy import Engine, text

from app.auth.firebase import GoogleKeys, get_google_keys
from app.main import app
from tests.conftest import ClientFactory
from tests.firebase_tokens import PHONE, firebase_token


def test_login_then_me(make_client: ClientFactory, engine: Engine) -> None:
    client = make_client()
    first = client.post("/v1/auth/session", json={"firebase_id_token": firebase_token()})
    assert first.status_code == 200
    body = first.json()
    assert body["user"]["phone"] == PHONE
    assert body["expires_in"] == 1800

    me = client.get("/v1/me", headers={"Authorization": f"Bearer {body['access_token']}"})
    assert me.status_code == 200
    assert me.json() == body["user"]

    again = client.post("/v1/auth/session", json={"firebase_id_token": firebase_token()})
    assert again.json()["user"]["id"] == body["user"]["id"]
    with engine.connect() as conn:
        assert conn.execute(text("SELECT count(*) FROM app.app_user")).scalar() == 1


def test_bad_token_is_a_401_problem(make_client: ClientFactory) -> None:
    resp = make_client().post("/v1/auth/session", json={"firebase_id_token": "nope"})
    assert resp.status_code == 401
    assert resp.headers["content-type"] == "application/problem+json"
    assert resp.json()["code"] == "invalid_token"


def test_validation_errors_do_not_echo_the_token(make_client: ClientFactory) -> None:
    secret = "s" * 5000
    resp = make_client().post("/v1/auth/session", json={"firebase_id_token": secret})
    assert resp.status_code == 422
    assert "sss" not in resp.text


def test_phones_outside_india_are_refused(make_client: ClientFactory) -> None:
    token = firebase_token(phone="+12025550123")
    resp = make_client().post("/v1/auth/session", json={"firebase_id_token": token})
    assert resp.status_code == 403
    assert resp.json()["code"] == "phone_region_not_allowed"


def test_login_attempts_are_limited_per_ip(make_client: ClientFactory) -> None:
    client = make_client(LOGIN_LIMIT_PER_IP="3")
    codes = [
        client.post(
            "/v1/auth/session",
            json={"firebase_id_token": "nope"},
            headers={"X-Forwarded-For": f"10.0.0.{i}"},  # a forged header must not help
        ).status_code
        for i in range(5)
    ]
    assert codes == [401, 401, 401, 429, 429]
    resp = client.post("/v1/auth/session", json={"firebase_id_token": firebase_token()})
    assert resp.json()["code"] == "rate_limited"
    assert 0 < int(resp.headers["retry-after"]) <= 600


def test_login_attempts_are_limited_per_phone(make_client: ClientFactory) -> None:
    client = make_client(LOGIN_LIMIT_PER_PHONE="1")
    body = {"firebase_id_token": firebase_token()}
    assert client.post("/v1/auth/session", json=body).status_code == 200
    assert client.post("/v1/auth/session", json=body).status_code == 429
    other = {"firebase_id_token": firebase_token(phone="+919876500000")}
    assert client.post("/v1/auth/session", json=other).status_code == 200


def test_signed_in_requests_are_limited_per_user(make_client: ClientFactory) -> None:
    client = make_client(API_LIMIT_PER_USER="2")
    token = client.post("/v1/auth/session", json={"firebase_id_token": firebase_token()}).json()[
        "access_token"
    ]
    headers = {"Authorization": f"Bearer {token}"}
    assert [client.get("/v1/me", headers=headers).status_code for _ in range(3)] == [200, 200, 429]


def test_disabled_user_is_locked_out_at_once(make_client: ClientFactory, engine: Engine) -> None:
    client = make_client()
    login = {"firebase_id_token": firebase_token()}
    token = client.post("/v1/auth/session", json=login).json()["access_token"]
    with engine.begin() as conn:
        conn.execute(text("UPDATE app.app_user SET disabled_at = now()"))
    me = client.get("/v1/me", headers={"Authorization": f"Bearer {token}"})
    assert me.status_code == 403
    assert client.post("/v1/auth/session", json=login).status_code == 403


def test_me_needs_a_token_we_issued(make_client: ClientFactory) -> None:
    client = make_client()
    now = int(time.time())
    claims = {
        "iss": "mechmind-core-api",
        "aud": "mechmind-app",
        "sub": "0193f0a0-0000-7000-8000-000000000000",
        "iat": now,
    }
    forged = jwt.encode({**claims, "exp": now + 60}, "x" * 32, algorithm="HS256")
    expired = jwt.encode({**claims, "exp": now - 60}, "k" * 32, algorithm="HS256")
    assert client.get("/v1/me").status_code == 401
    for token in (forged, expired, firebase_token()):
        resp = client.get("/v1/me", headers={"Authorization": f"Bearer {token}"})
        assert resp.status_code == 401


def test_login_is_off_until_configured(make_client: ClientFactory) -> None:
    client = make_client(FIREBASE_PROJECT_ID="", JWT_SIGNING_KEY="")
    resp = client.post("/v1/auth/session", json={"firebase_id_token": firebase_token()})
    assert resp.status_code == 503
    assert client.get("/v1/me").status_code == 503
    assert client.get("/v1/ping").status_code == 200


def test_google_outage_is_a_503_not_a_rejection(make_client: ClientFactory) -> None:
    client = make_client()

    def down() -> dict[str, object]:
        raise OSError("down")

    app.dependency_overrides[get_google_keys] = lambda: GoogleKeys(fetch=down)
    resp = client.post("/v1/auth/session", json={"firebase_id_token": firebase_token()})
    assert resp.status_code == 503


def test_phone_and_ip_are_not_stored_in_rate_limits(
    make_client: ClientFactory, engine: Engine
) -> None:
    make_client().post("/v1/auth/session", json={"firebase_id_token": firebase_token()})
    with engine.connect() as conn:
        buckets = conn.execute(text("SELECT bucket FROM app.rate_limit")).scalars().all()
    assert len(buckets) == 2
    assert not any(PHONE in b or "testclient" in b for b in buckets)
