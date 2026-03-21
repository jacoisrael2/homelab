"""initial schema

Revision ID: 0001
Revises:
Create Date: 2026-03-20
"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects.postgresql import UUID

revision = "0001"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.execute('CREATE EXTENSION IF NOT EXISTS "pgcrypto"')

    op.create_table(
        "currencies",
        sa.Column("code", sa.String(10), primary_key=True),
        sa.Column("name", sa.String(100), nullable=False),
        sa.Column("symbol", sa.String(10), nullable=False),
        sa.Column("type", sa.String(20), nullable=False),
        sa.Column("is_active", sa.Boolean, nullable=False, server_default="true"),
        sa.Column("peg_to", sa.String(10), sa.ForeignKey("currencies.code"), nullable=True),
        sa.CheckConstraint("type IN ('fiat', 'stablecoin')", name="currencies_type_check"),
    )

    op.bulk_insert(
        sa.table(
            "currencies",
            sa.column("code", sa.String),
            sa.column("name", sa.String),
            sa.column("symbol", sa.String),
            sa.column("type", sa.String),
            sa.column("is_active", sa.Boolean),
            sa.column("peg_to", sa.String),
        ),
        [
            {"code": "BRL",  "name": "Brazilian Real", "symbol": "R$",   "type": "fiat",        "is_active": True, "peg_to": None},
            {"code": "EUR",  "name": "Euro",           "symbol": "€",    "type": "fiat",        "is_active": True, "peg_to": None},
            {"code": "USD",  "name": "US Dollar",      "symbol": "$",    "type": "fiat",        "is_active": True, "peg_to": None},
            {"code": "USDC", "name": "USD Coin",       "symbol": "USDC", "type": "stablecoin",  "is_active": True, "peg_to": "USD"},
            {"code": "USDT", "name": "Tether",         "symbol": "USDT", "type": "stablecoin",  "is_active": True, "peg_to": "USD"},
        ],
    )

    op.create_table(
        "exchange_rates",
        sa.Column("id", sa.Integer, primary_key=True, autoincrement=True),
        sa.Column("base_currency", sa.String(10), sa.ForeignKey("currencies.code"), nullable=False),
        sa.Column("target_currency", sa.String(10), sa.ForeignKey("currencies.code"), nullable=False),
        sa.Column("rate", sa.Numeric(20, 10), nullable=False),
        sa.Column("source", sa.String(50), nullable=True),
        sa.Column("fetched_at", sa.TIMESTAMP(timezone=True), nullable=False, server_default=sa.text("NOW()")),
        sa.UniqueConstraint("base_currency", "target_currency", name="uq_exchange_rates_pair"),
    )

    op.create_table(
        "trips",
        sa.Column("id", UUID(as_uuid=True), primary_key=True, server_default=sa.text("gen_random_uuid()")),
        sa.Column("name", sa.String(255), nullable=False),
        sa.Column("description", sa.Text, nullable=True),
        sa.Column("start_date", sa.Date, nullable=False),
        sa.Column("end_date", sa.Date, nullable=False),
        sa.Column("total_budget", sa.Numeric(15, 2), nullable=False),
        sa.Column("base_currency_code", sa.String(10), sa.ForeignKey("currencies.code"), nullable=False),
        sa.Column("created_at", sa.TIMESTAMP(timezone=True), nullable=False, server_default=sa.text("NOW()")),
        sa.Column("updated_at", sa.TIMESTAMP(timezone=True), nullable=False, server_default=sa.text("NOW()")),
    )

    op.create_table(
        "destinations",
        sa.Column("id", UUID(as_uuid=True), primary_key=True, server_default=sa.text("gen_random_uuid()")),
        sa.Column("trip_id", UUID(as_uuid=True), sa.ForeignKey("trips.id", ondelete="CASCADE"), nullable=False),
        sa.Column("city", sa.String(255), nullable=False),
        sa.Column("country", sa.String(255), nullable=False),
        sa.Column("arrival_date", sa.Date, nullable=False),
        sa.Column("departure_date", sa.Date, nullable=False),
        sa.Column("accommodation_name", sa.String(255), nullable=True),
        sa.Column("accommodation_address", sa.Text, nullable=True),
        sa.Column("transport_type", sa.String(100), nullable=True),
        sa.Column("notes", sa.Text, nullable=True),
        sa.Column("status", sa.String(20), nullable=False, server_default="'upcoming'"),
        sa.Column("sort_order", sa.Integer, nullable=False, server_default="0"),
        sa.Column("created_at", sa.TIMESTAMP(timezone=True), nullable=False, server_default=sa.text("NOW()")),
        sa.CheckConstraint("status IN ('upcoming', 'current', 'completed')", name="destinations_status_check"),
    )

    op.create_table(
        "activities",
        sa.Column("id", UUID(as_uuid=True), primary_key=True, server_default=sa.text("gen_random_uuid()")),
        sa.Column("destination_id", UUID(as_uuid=True), sa.ForeignKey("destinations.id", ondelete="CASCADE"), nullable=False),
        sa.Column("name", sa.String(255), nullable=False),
        sa.Column("activity_date", sa.Date, nullable=True),
        sa.Column("activity_time", sa.Time, nullable=True),
        sa.Column("description", sa.Text, nullable=True),
        sa.Column("estimated_cost", sa.Numeric(15, 2), nullable=True),
        sa.Column("currency_code", sa.String(10), sa.ForeignKey("currencies.code"), nullable=True),
        sa.Column("created_at", sa.TIMESTAMP(timezone=True), nullable=False, server_default=sa.text("NOW()")),
    )

    op.create_table(
        "expense_categories",
        sa.Column("id", sa.Integer, primary_key=True, autoincrement=True),
        sa.Column("name", sa.String(100), nullable=False),
        sa.Column("icon", sa.String(50), nullable=True),
        sa.Column("color", sa.String(20), nullable=True),
        sa.Column("is_default", sa.Boolean, nullable=False, server_default="true"),
    )

    op.bulk_insert(
        sa.table(
            "expense_categories",
            sa.column("name", sa.String),
            sa.column("icon", sa.String),
            sa.column("color", sa.String),
            sa.column("is_default", sa.Boolean),
        ),
        [
            {"name": "Food",          "icon": "🍽️", "color": "#f59e0b", "is_default": True},
            {"name": "Transport",     "icon": "🚌", "color": "#3b82f6", "is_default": True},
            {"name": "Accommodation", "icon": "🏨", "color": "#8b5cf6", "is_default": True},
            {"name": "Activities",    "icon": "🎭", "color": "#10b981", "is_default": True},
            {"name": "Shopping",      "icon": "🛍️", "color": "#f43f5e", "is_default": True},
            {"name": "Emergency",     "icon": "💊", "color": "#ef4444", "is_default": True},
            {"name": "Flights",       "icon": "✈️", "color": "#0ea5e9", "is_default": True},
        ],
    )

    op.create_table(
        "expenses",
        sa.Column("id", UUID(as_uuid=True), primary_key=True, server_default=sa.text("gen_random_uuid()")),
        sa.Column("trip_id", UUID(as_uuid=True), sa.ForeignKey("trips.id", ondelete="CASCADE"), nullable=False),
        sa.Column("destination_id", UUID(as_uuid=True), sa.ForeignKey("destinations.id", ondelete="SET NULL"), nullable=True),
        sa.Column("category_id", sa.Integer, sa.ForeignKey("expense_categories.id"), nullable=False),
        sa.Column("amount", sa.Numeric(15, 2), nullable=False),
        sa.Column("currency_code", sa.String(10), sa.ForeignKey("currencies.code"), nullable=False),
        sa.Column("amount_in_base", sa.Numeric(15, 2), nullable=False),
        sa.Column("exchange_rate_used", sa.Numeric(20, 10), nullable=True),
        sa.Column("description", sa.Text, nullable=True),
        sa.Column("expense_date", sa.Date, nullable=False),
        sa.Column("receipt_url", sa.Text, nullable=True),
        sa.Column("created_at", sa.TIMESTAMP(timezone=True), nullable=False, server_default=sa.text("NOW()")),
        sa.Column("updated_at", sa.TIMESTAMP(timezone=True), nullable=False, server_default=sa.text("NOW()")),
    )

    op.create_table(
        "trip_currency_settings",
        sa.Column("trip_id", UUID(as_uuid=True), sa.ForeignKey("trips.id", ondelete="CASCADE"), primary_key=True),
        sa.Column("base_currency_code", sa.String(10), sa.ForeignKey("currencies.code"), nullable=False),
        sa.Column("auto_convert", sa.Boolean, nullable=False, server_default="true"),
        sa.Column("custom_usdc_rate", sa.Numeric(20, 10), nullable=True),
        sa.Column("custom_usdt_rate", sa.Numeric(20, 10), nullable=True),
    )

    # Indexes
    op.create_index("idx_destinations_trip_id",    "destinations", ["trip_id"])
    op.create_index("idx_activities_dest_id",       "activities",   ["destination_id"])
    op.create_index("idx_expenses_trip_id",         "expenses",     ["trip_id"])
    op.create_index("idx_expenses_destination_id",  "expenses",     ["destination_id"])
    op.create_index("idx_expenses_date",            "expenses",     ["expense_date"])
    op.create_index("idx_exchange_rates_pair",      "exchange_rates", ["base_currency", "target_currency"])

    # updated_at trigger
    op.execute("""
        CREATE OR REPLACE FUNCTION update_updated_at()
        RETURNS TRIGGER AS $$
        BEGIN
            NEW.updated_at = NOW();
            RETURN NEW;
        END;
        $$ LANGUAGE plpgsql
    """)
    op.execute("""
        CREATE TRIGGER trips_updated_at
        BEFORE UPDATE ON trips
        FOR EACH ROW EXECUTE FUNCTION update_updated_at()
    """)
    op.execute("""
        CREATE TRIGGER expenses_updated_at
        BEFORE UPDATE ON expenses
        FOR EACH ROW EXECUTE FUNCTION update_updated_at()
    """)


def downgrade() -> None:
    op.execute("DROP TRIGGER IF EXISTS expenses_updated_at ON expenses")
    op.execute("DROP TRIGGER IF EXISTS trips_updated_at ON trips")
    op.execute("DROP FUNCTION IF EXISTS update_updated_at")
    op.drop_table("trip_currency_settings")
    op.drop_table("expenses")
    op.drop_table("expense_categories")
    op.drop_table("activities")
    op.drop_table("destinations")
    op.drop_table("trips")
    op.drop_table("exchange_rates")
    op.drop_table("currencies")
