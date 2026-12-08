"""episode steps

Revision ID: 7b2e9d4c1a55
Revises: 3a1f6c2d9b10
Create Date: 2026-12-08 14:00:00

"""

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision = "7b2e9d4c1a55"
down_revision = "3a1f6c2d9b10"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column(
        "episodes",
        sa.Column("steps", postgresql.ARRAY(sa.Text()), server_default="{}", nullable=False),
    )


def downgrade() -> None:
    op.drop_column("episodes", "steps")
