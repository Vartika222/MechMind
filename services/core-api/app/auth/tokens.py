"""core-api's own access tokens (HS256, short-lived)."""

import time
import uuid

import jwt

from app.config import Settings

ISSUER = "mechmind-core-api"
AUDIENCE = "mechmind-app"


def issue_access_token(user_id: uuid.UUID, settings: Settings) -> str:
    now = int(time.time())
    return jwt.encode(
        {
            "iss": ISSUER,
            "aud": AUDIENCE,
            "sub": str(user_id),
            "iat": now,
            "exp": now + settings.access_token_ttl_seconds,
        },
        settings.jwt_signing_key.get_secret_value(),
        algorithm="HS256",
    )


def read_access_token(token: str, settings: Settings) -> uuid.UUID | None:
    """The user id, or None if the token isn't one of ours or has expired."""
    try:
        claims = jwt.decode(
            token,
            settings.jwt_signing_key.get_secret_value(),
            algorithms=["HS256"],
            audience=AUDIENCE,
            issuer=ISSUER,
            options={"require": ["exp", "iat", "aud", "iss", "sub"]},
        )
        return uuid.UUID(claims["sub"])
    except (jwt.PyJWTError, ValueError):
        return None
