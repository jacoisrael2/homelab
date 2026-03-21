"""add spiritual_guide to destinations

Revision ID: 0007
Revises: 0006
Create Date: 2026-03-21
"""

from alembic import op
import sqlalchemy as sa

revision = "0007"
down_revision = "0006"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column("destinations", sa.Column("spiritual_guide", sa.Text(), nullable=True))


def downgrade() -> None:
    op.drop_column("destinations", "spiritual_guide")
