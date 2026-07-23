"""Link published requests to intakes and add a durable email outbox.

Revision ID: 20260722_0003
Revises: 20260722_0002
Create Date: 2026-07-22
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "20260722_0003"
down_revision: str | None = "20260722_0002"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "published_requests",
        sa.Column("id", sa.String(length=36), nullable=False),
        sa.Column("intake_id", sa.String(length=36), nullable=False),
        sa.Column("public_code", sa.String(length=64), nullable=False),
        sa.Column("category", sa.String(length=32), nullable=False),
        sa.Column("urgency", sa.String(length=16), nullable=False),
        sa.Column("public_summary", sa.String(length=180), nullable=False),
        sa.Column("public_description", sa.Text(), nullable=False),
        sa.Column("public_location_label", sa.String(length=120), nullable=False),
        sa.Column("estimated_cost_min", sa.Integer(), nullable=False),
        sa.Column("estimated_cost_max", sa.Integer(), nullable=False),
        sa.Column("currency", sa.String(length=3), nullable=False),
        sa.Column("verification_time", sa.DateTime(timezone=True), nullable=False),
        sa.Column("verification_attestation", sa.String(length=180), nullable=False),
        sa.Column("status", sa.String(length=32), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(
            ["intake_id"],
            ["private_intakes.id"],
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("intake_id"),
        sa.UniqueConstraint("public_code"),
    )
    op.create_index(
        "ix_published_requests_status_created_at",
        "published_requests",
        ["status", "created_at"],
    )

    op.create_table(
        "email_notifications",
        sa.Column("id", sa.String(length=36), nullable=False),
        sa.Column("offer_id", sa.String(length=36), nullable=False),
        sa.Column("recipient_ciphertext", sa.Text(), nullable=False),
        sa.Column("payload_ciphertext", sa.Text(), nullable=False),
        sa.Column("status", sa.String(length=16), nullable=False),
        sa.Column("attempts", sa.Integer(), nullable=False),
        sa.Column("last_error", sa.String(length=120), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("sent_at", sa.DateTime(timezone=True), nullable=True),
        sa.ForeignKeyConstraint(
            ["offer_id"],
            ["private_help_offers.id"],
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("offer_id"),
    )
    op.create_index(
        "ix_email_notifications_status_created_at",
        "email_notifications",
        ["status", "created_at"],
    )

    with op.batch_alter_table("private_help_offers") as batch_op:
        batch_op.add_column(
            sa.Column(
                "request_fingerprint",
                sa.String(length=64),
                nullable=False,
                server_default="legacy",
            )
        )
        batch_op.alter_column("request_fingerprint", server_default=None)


def downgrade() -> None:
    with op.batch_alter_table("private_help_offers") as batch_op:
        batch_op.drop_column("request_fingerprint")
    op.drop_index(
        "ix_email_notifications_status_created_at",
        table_name="email_notifications",
    )
    op.drop_table("email_notifications")
    op.drop_index(
        "ix_published_requests_status_created_at",
        table_name="published_requests",
    )
    op.drop_table("published_requests")
