"""briefing category

Revision ID: 3a1f6c2d9b10
Revises: cf0b20987f89
Create Date: 2026-12-03 23:30:00

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "3a1f6c2d9b10"
down_revision: Union[str, Sequence[str], None] = "cf0b20987f89"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # Existing briefings get "general", the broadest search
    op.add_column(
        "briefings",
        sa.Column("category", sa.String(length=16), server_default="general", nullable=False),
    )


def downgrade() -> None:
    op.drop_column("briefings", "category")
