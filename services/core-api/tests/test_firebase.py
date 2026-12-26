import time
from typing import Any

import jwt
import pytest

from app.auth.firebase import GoogleKeys, InvalidFirebaseToken, KeysUnavailable, verified_phone
from tests.firebase_tokens import KID, OTHER_KEY, PHONE, PROJECT, firebase_token, jwks


def test_valid_token_gives_the_phone() -> None:
    assert verified_phone(firebase_token(), PROJECT, GoogleKeys(fetch=jwks)) == PHONE


@pytest.mark.parametrize(
    "token",
    [
        pytest.param("not-a-jwt", id="garbage"),
        pytest.param(firebase_token(key=OTHER_KEY), id="signed by someone else"),
        pytest.param(firebase_token(aud="other-project"), id="another project's token"),
        pytest.param(firebase_token(iss="https://evil.example"), id="wrong issuer"),
        pytest.param(firebase_token(exp=int(time.time()) - 60), id="expired"),
        pytest.param(firebase_token(auth_time=int(time.time()) + 600), id="future auth_time"),
        pytest.param(firebase_token(sub=""), id="no subject"),
        pytest.param(firebase_token(provider="password"), id="not phone sign-in"),
        pytest.param(firebase_token(phone=None), id="no phone"),
        pytest.param(
            jwt.encode({"aud": PROJECT}, "x" * 32, algorithm="HS256", headers={"kid": KID}),
            id="HS256 token",
        ),
        pytest.param(jwt.encode({"aud": PROJECT}, "", algorithm="none"), id="unsigned"),
    ],
)
def test_bad_tokens_are_rejected(token: str) -> None:
    with pytest.raises(InvalidFirebaseToken):
        verified_phone(token, PROJECT, GoogleKeys(fetch=jwks))


def test_unknown_key_ids_cannot_make_us_hammer_google() -> None:
    fetches = 0
    now = 1000.0

    def fetch() -> dict[str, Any]:
        nonlocal fetches
        fetches += 1
        return jwks()

    keys = GoogleKeys(fetch=fetch, clock=lambda: now)
    for i in range(50):
        with pytest.raises(InvalidFirebaseToken):
            keys.get(f"made-up-{i}")
    assert fetches == 1

    now += 31  # a real rotation is still picked up
    assert keys.get(KID).key_id == KID
    with pytest.raises(InvalidFirebaseToken):
        keys.get("made-up")
    assert fetches == 2


def test_cached_keys_survive_a_google_outage() -> None:
    up = True
    now = 1000.0

    def fetch() -> dict[str, Any]:
        if not up:
            raise OSError("down")
        return jwks()

    keys = GoogleKeys(fetch=fetch, clock=lambda: now)
    keys.get(KID)
    up = False
    now += 7200
    assert keys.get(KID).key_id == KID
    now += 25 * 3600
    with pytest.raises(KeysUnavailable):
        keys.get(KID)
