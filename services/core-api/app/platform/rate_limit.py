"""Fixed-window rate limits in Postgres.

Postgres, not Redis, so there is no extra service to pay for, and limits still hold across
restarts and several API instances. Reuse `enforce` for any endpoint that will cost money
(LLM, speech): one bucket per user plus one global bucket as a daily budget.
"""

import hashlib
import hmac
import math
import random
from datetime import datetime

from sqlalchemy import DateTime, Engine, Integer, Text, text
from sqlalchemy.orm import Mapped, mapped_column

from app.config import get_settings
from app.db import Base
from app.platform.problems import Problem

PRUNE_PROBABILITY = 0.01


class RateLimit(Base):
    __tablename__ = "rate_limit"

    bucket: Mapped[str] = mapped_column(Text, primary_key=True)
    count: Mapped[int] = mapped_column(Integer)
    expires_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), index=True)


# The count stops one past the limit, so a flood can't overflow it.
_HIT = text("""
INSERT INTO app.rate_limit AS r (bucket, count, expires_at)
VALUES (:bucket, 1, now() + make_interval(secs => :window))
ON CONFLICT (bucket) DO UPDATE SET
  count = CASE WHEN r.expires_at <= now() THEN 1 ELSE LEAST(r.count + 1, :limit + 1) END,
  expires_at = CASE WHEN r.expires_at <= now() THEN excluded.expires_at ELSE r.expires_at END
RETURNING count, extract(epoch FROM expires_at - now())
""")


def _bucket(scope: str, subject: str) -> str:
    """Phones and IPs are personal data, so only a keyed hash of them is stored."""
    key = get_settings().jwt_signing_key.get_secret_value().encode()
    return f"{scope}:{hmac.new(key, subject.encode(), hashlib.sha256).hexdigest()}"


def enforce(engine: Engine, scope: str, subject: str, limit: int, window_seconds: int) -> None:
    """Count one hit, and raise a 429 problem once `limit` is passed within the window."""
    # Own transaction: the hit must stay counted even if the request later fails.
    with engine.begin() as conn:
        count, remaining = conn.execute(
            _HIT,
            {"bucket": _bucket(scope, subject), "window": window_seconds, "limit": limit},
        ).one()
        if random.random() < PRUNE_PROBABILITY:
            conn.execute(
                text(
                    "DELETE FROM app.rate_limit WHERE bucket IN (SELECT bucket FROM app.rate_limit"
                    " WHERE expires_at < now() LIMIT 1000 FOR UPDATE SKIP LOCKED)"
                )
            )
    if count > limit:
        raise Problem(
            429,
            "rate_limited",
            "Too many requests, try again later",
            {"Retry-After": str(max(1, math.ceil(remaining)))},
        )
