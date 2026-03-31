"""create travel_notes table

Revision ID: 0016
Revises: 0015
Create Date: 2026-03-31
"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects.postgresql import UUID

revision = '0016'
down_revision = '0015'
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        'travel_notes',
        sa.Column('id', sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column('trip_id', UUID(as_uuid=False), sa.ForeignKey('trips.id', ondelete='CASCADE'), nullable=False),
        sa.Column('destination_id', UUID(as_uuid=False), sa.ForeignKey('destinations.id', ondelete='SET NULL'), nullable=True),
        sa.Column('title', sa.String(300), nullable=False),
        sa.Column('content', sa.Text(), nullable=False),
        sa.Column('category', sa.String(50), nullable=False, server_default='general'),
        sa.Column('priority', sa.String(20), nullable=False, server_default='medium'),
        sa.Column('is_done', sa.Boolean(), nullable=False, server_default='false'),
        sa.Column('tags', sa.String(500), nullable=True),
        sa.Column('order_index', sa.Integer(), nullable=False, server_default='0'),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
    )
    op.create_index('ix_travel_notes_trip_id', 'travel_notes', ['trip_id'])
    op.create_index('ix_travel_notes_destination_id', 'travel_notes', ['destination_id'])


def downgrade():
    op.drop_index('ix_travel_notes_destination_id', 'travel_notes')
    op.drop_index('ix_travel_notes_trip_id', 'travel_notes')
    op.drop_table('travel_notes')
