"""add maps fields to destinations

Revision ID: 0017
Revises: 0016
Create Date: 2026-04-05
"""
from alembic import op
import sqlalchemy as sa

revision = '0017'
down_revision = '0016'
branch_labels = None
depends_on = None


def upgrade():
    op.add_column('destinations', sa.Column('place_id', sa.String(200), nullable=True))
    op.add_column('destinations', sa.Column('maps_url', sa.String(500), nullable=True))
    op.add_column('destinations', sa.Column('address', sa.String(300), nullable=True))


def downgrade():
    op.drop_column('destinations', 'address')
    op.drop_column('destinations', 'maps_url')
    op.drop_column('destinations', 'place_id')
