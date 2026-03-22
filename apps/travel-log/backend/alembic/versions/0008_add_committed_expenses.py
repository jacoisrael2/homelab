"""add committed_expenses table

Revision ID: 0008
Revises: 0007
Create Date: 2026-03-22
"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects.postgresql import UUID, TIMESTAMP

revision = "0008"
down_revision = "0007"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "committed_expenses",
        sa.Column("id", UUID(as_uuid=False), primary_key=True),
        sa.Column(
            "trip_id",
            UUID(as_uuid=False),
            sa.ForeignKey("trips.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("name", sa.String(255), nullable=False),
        sa.Column("category", sa.String(50), nullable=False, server_default="other"),
        sa.Column("amount", sa.Numeric(15, 2), nullable=False),
        sa.Column("currency_code", sa.String(10), nullable=False, server_default="EUR"),
        sa.Column("amount_in_base", sa.Numeric(15, 2), nullable=True),
        sa.Column("due_date", sa.Date, nullable=False),
        sa.Column("destination", sa.String(255), nullable=True),
        sa.Column("confirmation_code", sa.String(100), nullable=True),
        sa.Column("payment_method", sa.String(50), nullable=False, server_default="wise"),
        sa.Column("notes", sa.Text, nullable=True),
        sa.Column("status", sa.String(20), nullable=False, server_default="pending"),
        sa.Column(
            "created_at",
            TIMESTAMP(timezone=True),
            server_default=sa.func.now(),
            nullable=False,
        ),
    )
    op.create_index("ix_committed_expenses_trip_id", "committed_expenses", ["trip_id"])
    op.create_index("ix_committed_expenses_status", "committed_expenses", ["status"])
    op.create_index("ix_committed_expenses_due_date", "committed_expenses", ["due_date"])


def downgrade() -> None:
    op.drop_index("ix_committed_expenses_due_date", "committed_expenses")
    op.drop_index("ix_committed_expenses_status", "committed_expenses")
    op.drop_index("ix_committed_expenses_trip_id", "committed_expenses")
    op.drop_table("committed_expenses")
