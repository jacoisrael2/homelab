"""add payment_method to expenses

Revision ID: 0011
Revises: 0010
Create Date: 2026-03-26
"""
from alembic import op
import sqlalchemy as sa

revision = '0011'
down_revision = '0010'
branch_labels = None
depends_on = None

def upgrade():
    op.add_column('expenses', sa.Column('payment_method', sa.String(50), nullable=True))

def downgrade():
    op.drop_column('expenses', 'payment_method')
