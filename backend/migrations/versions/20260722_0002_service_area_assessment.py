"""Add privacy-preserving service-area assessment fields.

Revision ID: 20260722_0002
Revises: 20260722_0001
Create Date: 2026-07-22
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "20260722_0002"
down_revision: str | None = "20260722_0001"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    with op.batch_alter_table("private_intakes") as batch_op:
        batch_op.add_column(sa.Column("request_fingerprint", sa.String(length=64)))
        batch_op.add_column(sa.Column("location_decision", sa.String(length=16)))
        batch_op.add_column(sa.Column("location_accuracy_band", sa.String(length=16)))
        batch_op.add_column(sa.Column("location_reason_code", sa.String(length=64)))
        batch_op.add_column(sa.Column("service_area_policy_version", sa.String(length=64)))
        batch_op.add_column(sa.Column("location_checked_at", sa.DateTime(timezone=True)))

    op.execute(
        sa.text(
            """
            UPDATE private_intakes
            SET location_decision = 'uncertain',
                location_accuracy_band = 'not-provided',
                location_reason_code = 'legacy-unassessed',
                service_area_policy_version = 'legacy'
            """
        )
    )

    with op.batch_alter_table("private_intakes") as batch_op:
        batch_op.alter_column("location_decision", existing_type=sa.String(16), nullable=False)
        batch_op.alter_column(
            "location_accuracy_band",
            existing_type=sa.String(16),
            nullable=False,
        )
        batch_op.alter_column(
            "location_reason_code",
            existing_type=sa.String(64),
            nullable=False,
        )
        batch_op.alter_column(
            "service_area_policy_version",
            existing_type=sa.String(64),
            nullable=False,
        )


def downgrade() -> None:
    with op.batch_alter_table("private_intakes") as batch_op:
        batch_op.drop_column("location_checked_at")
        batch_op.drop_column("service_area_policy_version")
        batch_op.drop_column("location_reason_code")
        batch_op.drop_column("location_accuracy_band")
        batch_op.drop_column("location_decision")
        batch_op.drop_column("request_fingerprint")
