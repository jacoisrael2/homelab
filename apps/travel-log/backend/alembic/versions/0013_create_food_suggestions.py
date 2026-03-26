"""create food_suggestions table

Revision ID: 0013
Revises: 0012
Create Date: 2026-03-26
"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects.postgresql import UUID

revision = '0013'
down_revision = '0012'
branch_labels = None
depends_on = None

def upgrade():
    op.create_table(
        'food_suggestions',
        sa.Column('id', sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column('trip_id', UUID(as_uuid=True), sa.ForeignKey('trips.id', ondelete='CASCADE'), nullable=False),
        sa.Column('destination_id', UUID(as_uuid=True), sa.ForeignKey('destinations.id', ondelete='CASCADE'), nullable=False),
        sa.Column('city', sa.String(200), nullable=False),
        sa.Column('suggestions_json', sa.Text(), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.UniqueConstraint('trip_id', 'destination_id', name='uq_food_suggestions_trip_dest'),
    )

def downgrade():
    op.drop_table('food_suggestions')
