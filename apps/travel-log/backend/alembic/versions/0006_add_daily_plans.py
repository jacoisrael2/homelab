"""add daily_plans and plan_visits tables

Revision ID: 0006
Revises: 0005
Create Date: 2026-03-21
"""

from alembic import op
import sqlalchemy as sa

revision = "0006"
down_revision = "0005"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "daily_plans",
        sa.Column("id", sa.dialects.postgresql.UUID(as_uuid=False), primary_key=True, server_default=sa.text("gen_random_uuid()")),
        sa.Column("destination_id", sa.dialects.postgresql.UUID(as_uuid=False), sa.ForeignKey("destinations.id", ondelete="CASCADE"), nullable=False),
        sa.Column("trip_id", sa.dialects.postgresql.UUID(as_uuid=False), sa.ForeignKey("trips.id", ondelete="CASCADE"), nullable=False),
        sa.Column("plan_date", sa.Date(), nullable=False),
        sa.Column("day_number", sa.Integer(), nullable=True),
        sa.Column("notes", sa.Text(), nullable=True),
        sa.Column("transport_note", sa.Text(), nullable=True),
        sa.Column("is_travel_day", sa.Boolean(), nullable=False, server_default="false"),
        sa.Column("created_at", sa.TIMESTAMP(timezone=True), nullable=False, server_default=sa.text("now()")),
    )
    op.create_index("ix_daily_plans_destination_id", "daily_plans", ["destination_id"])
    op.create_index("ix_daily_plans_trip_id", "daily_plans", ["trip_id"])

    op.create_table(
        "plan_visits",
        sa.Column("id", sa.dialects.postgresql.UUID(as_uuid=False), primary_key=True, server_default=sa.text("gen_random_uuid()")),
        sa.Column("daily_plan_id", sa.dialects.postgresql.UUID(as_uuid=False), sa.ForeignKey("daily_plans.id", ondelete="CASCADE"), nullable=False),
        sa.Column("name", sa.String(255), nullable=False),
        sa.Column("category", sa.String(50), nullable=True),
        sa.Column("address", sa.Text(), nullable=True),
        sa.Column("latitude", sa.Float(), nullable=True),
        sa.Column("longitude", sa.Float(), nullable=True),
        sa.Column("visit_order", sa.Integer(), nullable=False, server_default="1"),
        sa.Column("estimated_duration_minutes", sa.Integer(), nullable=True),
        sa.Column("opening_time", sa.String(10), nullable=True),
        sa.Column("closing_time", sa.String(10), nullable=True),
        sa.Column("ticket_required", sa.Boolean(), nullable=False, server_default="false"),
        sa.Column("ticket_price", sa.Numeric(15, 2), nullable=True),
        sa.Column("ticket_currency", sa.String(10), nullable=True, server_default="'EUR'"),
        sa.Column("reservation_id", sa.dialects.postgresql.UUID(as_uuid=False), sa.ForeignKey("reservations.id", ondelete="SET NULL"), nullable=True),
        sa.Column("notes", sa.Text(), nullable=True),
        sa.Column("created_at", sa.TIMESTAMP(timezone=True), nullable=False, server_default=sa.text("now()")),
    )
    op.create_index("ix_plan_visits_daily_plan_id", "plan_visits", ["daily_plan_id"])


def downgrade() -> None:
    op.drop_table("plan_visits")
    op.drop_table("daily_plans")
