import secrets
import time
import uuid
from datetime import datetime

from sqlalchemy import CheckConstraint, DateTime, Text, Uuid, func
from sqlalchemy.orm import Mapped, mapped_column

from app.db import Base


def uuid7() -> uuid.UUID:
    """Time-ordered id (RFC 9562). Python's own uuid.uuid7 needs 3.14."""
    value = (time.time_ns() // 1_000_000) << 80 | secrets.randbits(80)
    value = value & ~(0xF << 76) | 0x7 << 76
    value = value & ~(0x3 << 62) | 0x2 << 62
    return uuid.UUID(int=value)


class AppUser(Base):
    __tablename__ = "app_user"
    __table_args__ = (CheckConstraint("lang IN ('en', 'hi')", name="app_user_lang_check"),)

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid7)
    # The phone is the identity: garage invites are addressed to it too.
    phone: Mapped[str] = mapped_column(Text, unique=True)
    name: Mapped[str | None] = mapped_column(Text)
    lang: Mapped[str] = mapped_column(Text, server_default="hi")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    last_login_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
    # Set by hand to lock someone out. Takes effect on their next request.
    disabled_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
