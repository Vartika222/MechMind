"""Baseline for the app schema.

Tables from docs/ARCHITECTURE.md §4 arrive in later revisions (W2: tenancy, users, jobs).

Revision ID: 0001
Revises:
Create Date: 2026-12-21
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "0001"
down_revision: str | None = None
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "schema_info",
        sa.Column("key", sa.Text(), primary_key=True),
        sa.Column("value", sa.Text(), nullable=False),
        schema="app",
    )
    op.execute("INSERT INTO app.schema_info (key, value) VALUES ('baseline', 'v1')")


def downgrade() -> None:
    op.drop_table("schema_info", schema="app")
