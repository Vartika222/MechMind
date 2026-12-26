"""Verifies Firebase ID tokens using Google's public keys.

Done with PyJWT, not firebase-admin, so the server never needs a Firebase service account
key: there is no Google credential here to leak.
Rules: https://firebase.google.com/docs/auth/admin/verify-id-tokens
"""

import json
import threading
import time
import urllib.request
from collections.abc import Callable
from functools import lru_cache
from typing import Any

import jwt

JWKS_URL = (
    "https://www.googleapis.com/service_accounts/v1/jwk/securetoken@system.gserviceaccount.com"
)
REFRESH_AFTER_SECONDS = 3600
RETRY_AFTER_SECONDS = 30
CLOCK_SKEW_SECONDS = 30


class InvalidFirebaseToken(Exception):
    pass


class KeysUnavailable(Exception):
    """Google's keys could not be loaded, so no token can be judged either way."""


def _fetch_jwks() -> dict[str, Any]:
    with urllib.request.urlopen(JWKS_URL, timeout=5) as response:
        data: dict[str, Any] = json.load(response)
    return data


class GoogleKeys:
    """Caches Google's signing keys.

    A forged token can name any key id, so unknown ids trigger at most one fetch per
    RETRY_AFTER_SECONDS. Otherwise callers could make us hammer Google.
    """

    def __init__(
        self,
        fetch: Callable[[], dict[str, Any]] = _fetch_jwks,
        clock: Callable[[], float] = time.monotonic,
    ) -> None:
        self._fetch = fetch
        self._clock = clock
        self._lock = threading.Lock()
        self._keys: dict[str, jwt.PyJWK] = {}
        self._fetched_at = float("-inf")
        self._tried_at = float("-inf")

    def get(self, kid: str) -> jwt.PyJWK:
        with self._lock:
            now = self._clock()
            stale = now - self._fetched_at > REFRESH_AFTER_SECONDS
            if (stale or kid not in self._keys) and now - self._tried_at > RETRY_AFTER_SECONDS:
                self._tried_at = now
                try:
                    keys = jwt.PyJWKSet.from_dict(self._fetch()).keys
                    self._keys = {k.key_id: k for k in keys if k.key_id}
                    self._fetched_at = now
                except (OSError, ValueError, jwt.PyJWTError):
                    # Keep the old keys through a short outage, but not forever.
                    if now - self._fetched_at > 24 * REFRESH_AFTER_SECONDS:
                        self._keys = {}
            if not self._keys:
                raise KeysUnavailable
            if kid not in self._keys:
                raise InvalidFirebaseToken("unknown signing key")
            return self._keys[kid]


@lru_cache
def get_google_keys() -> GoogleKeys:
    return GoogleKeys()


def verified_phone(token: str, project_id: str, keys: GoogleKeys) -> str:
    """The E.164 phone number that this ID token proves the caller controls."""
    try:
        header = jwt.get_unverified_header(token)
        kid = header.get("kid")
        if header.get("alg") != "RS256" or not isinstance(kid, str):
            raise InvalidFirebaseToken("unexpected token header")
        claims = jwt.decode(
            token,
            keys.get(kid),
            algorithms=["RS256"],
            audience=project_id,
            issuer=f"https://securetoken.google.com/{project_id}",
            leeway=CLOCK_SKEW_SECONDS,
            options={"require": ["exp", "iat", "aud", "iss", "sub", "auth_time"]},
        )
    except jwt.PyJWTError as exc:
        raise InvalidFirebaseToken(type(exc).__name__) from exc

    if not claims["sub"]:
        raise InvalidFirebaseToken("empty subject")
    auth_time = claims["auth_time"]
    if not isinstance(auth_time, int) or auth_time > time.time() + CLOCK_SKEW_SECONDS:
        raise InvalidFirebaseToken("auth_time in the future")
    firebase = claims.get("firebase")
    provider = firebase.get("sign_in_provider") if isinstance(firebase, dict) else None
    phone = claims.get("phone_number")
    if provider != "phone" or not isinstance(phone, str) or not phone:
        raise InvalidFirebaseToken("not a phone sign-in")
    return phone
