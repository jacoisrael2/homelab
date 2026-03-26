"""add scheduled charge fields to reservations

Revision ID: 0015
Revises: 0014
Create Date: 2026-03-26
"""
from alembic import op
import sqlalchemy as sa

revision = '0015'
down_revision = '0014'
branch_labels = None
depends_on = None


def upgrade():
    op.add_column('reservations', sa.Column('payment_method', sa.String(50), nullable=True))
    op.add_column('reservations', sa.Column('is_scheduled_charge', sa.Boolean(), server_default='false', nullable=False))
    op.add_column('reservations', sa.Column('already_charged', sa.Boolean(), server_default='false', nullable=False))


def downgrade():
    op.drop_column('reservations', 'already_charged')
    op.drop_column('reservations', 'is_scheduled_charge')
    op.drop_column('reservations', 'payment_method')
