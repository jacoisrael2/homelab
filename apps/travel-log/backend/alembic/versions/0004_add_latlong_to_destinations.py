"""add lat/lng to destinations

Revision ID: 0004
Revises: 0003
Create Date: 2026-03-21
"""

from alembic import op
import sqlalchemy as sa

revision = "0004"
down_revision = "0003"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column("destinations", sa.Column("latitude", sa.Float(), nullable=True))
    op.add_column("destinations", sa.Column("longitude", sa.Float(), nullable=True))


def downgrade() -> None:
    op.drop_column("destinations", "longitude")
    op.drop_column("destinations", "latitude")
