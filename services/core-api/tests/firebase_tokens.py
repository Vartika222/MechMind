"""Signs tokens shaped like Firebase's, with a key made up for the test run."""

import json
import time
from typing import Any

import jwt
from cryptography.hazmat.primitives.asymmetric import rsa

PROJECT = "mechmind-test"
PHONE = "+919876543210"
KID = "test-key"

_key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
OTHER_KEY = rsa.generate_private_key(public_exponent=65537, key_size=2048)


def jwks() -> dict[str, Any]:
    public = json.loads(jwt.algorithms.RSAAlgorithm.to_jwk(_key.public_key()))
    return {"keys": [{**public, "kid": KID, "alg": "RS256", "use": "sig"}]}


def firebase_token(
    phone: str | None = PHONE,
    provider: str = "phone",
    kid: str = KID,
    key: rsa.RSAPrivateKey = _key,
    **overrides: Any,
) -> str:
    now = int(time.time())
    claims: dict[str, Any] = {
        "iss": f"https://securetoken.google.com/{PROJECT}",
        "aud": PROJECT,
        "sub": "firebase-uid",
        "iat": now - 5,
        "auth_time": now - 5,
        "exp": now + 3600,
        "phone_number": phone,
        "firebase": {"sign_in_provider": provider},
    }
    claims.update(overrides)
    return jwt.encode(claims, key, algorithm="RS256", headers={"kid": kid})
