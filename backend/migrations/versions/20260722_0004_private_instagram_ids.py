"""Add encrypted optional Instagram IDs to intakes and offers.

Revision ID: 20260722_0004
Revises: 20260722_0003
Create Date: 2026-07-22
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "20260722_0004"
down_revision: str | None = "20260722_0003"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    with op.batch_alter_table("private_intakes") as batch_op:
        batch_op.add_column(sa.Column("instagram_ciphertext", sa.Text()))
    with op.batch_alter_table("private_help_offers") as batch_op:
        batch_op.add_column(sa.Column("instagram_ciphertext", sa.Text()))


def downgrade() -> None:
    with op.batch_alter_table("private_help_offers") as batch_op:
        batch_op.drop_column("instagram_ciphertext")
    with op.batch_alter_table("private_intakes") as batch_op:
        batch_op.drop_column("instagram_ciphertext")
