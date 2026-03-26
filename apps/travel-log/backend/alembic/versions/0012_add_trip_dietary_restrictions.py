"""add dietary_restrictions to trips

Revision ID: 0012
Revises: 0011
Create Date: 2026-03-26
"""
from alembic import op
import sqlalchemy as sa

revision = '0012'
down_revision = '0011'
branch_labels = None
depends_on = None

def upgrade():
    op.add_column('trips', sa.Column('dietary_restrictions', sa.Text(), nullable=True))
    op.add_column('trips', sa.Column('cuisine_notes', sa.Text(), nullable=True))

def downgrade():
    op.drop_column('trips', 'dietary_restrictions')
    op.drop_column('trips', 'cuisine_notes')
