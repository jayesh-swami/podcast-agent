"""drop briefing category

Revision ID: 9c4d1e7f2a38
Revises: 7b2e9d4c1a55
Create Date: 2026-12-08 16:00:00

"""

import sqlalchemy as sa
from alembic import op

revision = "9c4d1e7f2a38"
down_revision = "7b2e9d4c1a55"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.drop_column("briefings", "category")


def downgrade() -> None:
    op.add_column(
        "briefings",
        sa.Column("category", sa.String(length=16), server_default="general", nullable=False),
    )
