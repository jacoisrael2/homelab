"""add common fiat currencies (CHF, GBP, JPY, CAD, AUD, MXN)

Revision ID: 0009
Revises: 0008
Create Date: 2026-03-22
"""
from alembic import op
import sqlalchemy as sa

revision = "0009"
down_revision = "0008"
branch_labels = None
depends_on = None

CURRENCIES = [
    {"code": "CHF", "name": "Swiss Franc",       "symbol": "CHF", "type": "fiat", "is_active": True, "peg_to": None},
    {"code": "GBP", "name": "British Pound",     "symbol": "£",   "type": "fiat", "is_active": True, "peg_to": None},
    {"code": "JPY", "name": "Japanese Yen",      "symbol": "¥",   "type": "fiat", "is_active": True, "peg_to": None},
    {"code": "CAD", "name": "Canadian Dollar",   "symbol": "CA$", "type": "fiat", "is_active": True, "peg_to": None},
    {"code": "AUD", "name": "Australian Dollar", "symbol": "A$",  "type": "fiat", "is_active": True, "peg_to": None},
    {"code": "MXN", "name": "Mexican Peso",      "symbol": "MX$", "type": "fiat", "is_active": True, "peg_to": None},
]


def upgrade() -> None:
    currencies_table = sa.table(
        "currencies",
        sa.column("code", sa.String),
        sa.column("name", sa.String),
        sa.column("symbol", sa.String),
        sa.column("type", sa.String),
        sa.column("is_active", sa.Boolean),
        sa.column("peg_to", sa.String),
    )
    op.bulk_insert(currencies_table, CURRENCIES)


def downgrade() -> None:
    codes = [c["code"] for c in CURRENCIES]
    op.execute(
        f"DELETE FROM currencies WHERE code IN ({', '.join(repr(c) for c in codes)})"
    )
