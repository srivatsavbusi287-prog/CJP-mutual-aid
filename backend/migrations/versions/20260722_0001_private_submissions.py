"""Create encrypted private submission tables.

Revision ID: 20260722_0001
Revises:
Create Date: 2026-07-22
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "20260722_0001"
down_revision: str | None = None
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "private_intakes",
        sa.Column("id", sa.String(length=36), nullable=False),
        sa.Column("tracking_code", sa.String(length=64), nullable=False),
        sa.Column("idempotency_key", sa.String(length=128), nullable=True),
        sa.Column("need", sa.String(length=32), nullable=False),
        sa.Column("need_detail", sa.String(length=64), nullable=False),
        sa.Column("name_ciphertext", sa.Text(), nullable=False),
        sa.Column("email_ciphertext", sa.Text(), nullable=False),
        sa.Column("details_ciphertext", sa.Text(), nullable=False),
        sa.Column("status", sa.String(length=32), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("retention_expires_at", sa.DateTime(timezone=True), nullable=False),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("idempotency_key"),
        sa.UniqueConstraint("tracking_code"),
    )
    op.create_index(
        "ix_private_intakes_created_at",
        "private_intakes",
        ["created_at"],
    )
    op.create_index(
        "ix_private_intakes_retention_expires_at",
        "private_intakes",
        ["retention_expires_at"],
    )

    op.create_table(
        "private_help_offers",
        sa.Column("id", sa.String(length=36), nullable=False),
        sa.Column("reference_code", sa.String(length=64), nullable=False),
        sa.Column("idempotency_key", sa.String(length=128), nullable=True),
        sa.Column("public_code", sa.String(length=64), nullable=False),
        sa.Column("support_type", sa.String(length=32), nullable=False),
        sa.Column("name_ciphertext", sa.Text(), nullable=False),
        sa.Column("email_ciphertext", sa.Text(), nullable=False),
        sa.Column("message_ciphertext", sa.Text(), nullable=False),
        sa.Column("status", sa.String(length=32), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("retention_expires_at", sa.DateTime(timezone=True), nullable=False),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("idempotency_key"),
        sa.UniqueConstraint("reference_code"),
    )
    op.create_index(
        "ix_private_help_offers_created_at",
        "private_help_offers",
        ["created_at"],
    )
    op.create_index(
        "ix_private_help_offers_retention_expires_at",
        "private_help_offers",
        ["retention_expires_at"],
    )


def downgrade() -> None:
    op.drop_index(
        "ix_private_help_offers_retention_expires_at",
        table_name="private_help_offers",
    )
    op.drop_index(
        "ix_private_help_offers_created_at",
        table_name="private_help_offers",
    )
    op.drop_table("private_help_offers")
    op.drop_index(
        "ix_private_intakes_retention_expires_at",
        table_name="private_intakes",
    )
    op.drop_index("ix_private_intakes_created_at", table_name="private_intakes")
    op.drop_table("private_intakes")
