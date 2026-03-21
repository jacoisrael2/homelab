"""add accommodation details to destinations

Revision ID: 0005
Revises: 0004
Create Date: 2026-03-21
"""

from alembic import op
import sqlalchemy as sa

revision = "0005"
down_revision = "0004"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column("destinations", sa.Column("accommodation_checkin_date",  sa.Date(),          nullable=True))
    op.add_column("destinations", sa.Column("accommodation_checkin_time",  sa.String(10),       nullable=True))
    op.add_column("destinations", sa.Column("accommodation_checkout_date", sa.Date(),          nullable=True))
    op.add_column("destinations", sa.Column("accommodation_checkout_time", sa.String(10),       nullable=True))
    op.add_column("destinations", sa.Column("accommodation_confirmation",  sa.String(100),      nullable=True))
    op.add_column("destinations", sa.Column("accommodation_url",           sa.Text(),           nullable=True))
    op.add_column("destinations", sa.Column("accommodation_price",         sa.Numeric(15, 2),   nullable=True))
    op.add_column("destinations", sa.Column("accommodation_currency",      sa.String(10),       nullable=True, server_default="EUR"))


def downgrade() -> None:
    op.drop_column("destinations", "accommodation_currency")
    op.drop_column("destinations", "accommodation_price")
    op.drop_column("destinations", "accommodation_url")
    op.drop_column("destinations", "accommodation_confirmation")
    op.drop_column("destinations", "accommodation_checkout_time")
    op.drop_column("destinations", "accommodation_checkout_date")
    op.drop_column("destinations", "accommodation_checkin_time")
    op.drop_column("destinations", "accommodation_checkin_date")
