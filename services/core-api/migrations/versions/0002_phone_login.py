"""Users who log in by phone, and rate limit counters.

Garages and memberships arrive with tenancy (W2).

Revision ID: 0002
Revises: 0001
Create Date: 2026-12-23
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "0002"
down_revision: str | None = "0001"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "app_user",
        sa.Column("id", sa.Uuid(), primary_key=True),
        sa.Column("phone", sa.Text(), nullable=False, unique=True),
        sa.Column("name", sa.Text()),
        sa.Column("lang", sa.Text(), nullable=False, server_default="hi"),
        sa.Column(
            "created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()
        ),
        sa.Column(
            "last_login_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.func.now(),
        ),
        sa.Column("disabled_at", sa.DateTime(timezone=True)),
        sa.CheckConstraint("lang IN ('en', 'hi')", name="app_user_lang_check"),
        schema="app",
    )
    op.create_table(
        "rate_limit",
        sa.Column("bucket", sa.Text(), primary_key=True),
        sa.Column("count", sa.Integer(), nullable=False),
        sa.Column("expires_at", sa.DateTime(timezone=True), nullable=False),
        schema="app",
    )
    op.create_index("ix_app_rate_limit_expires_at", "rate_limit", ["expires_at"], schema="app")


def downgrade() -> None:
    op.drop_table("rate_limit", schema="app")
    op.drop_table("app_user", schema="app")
