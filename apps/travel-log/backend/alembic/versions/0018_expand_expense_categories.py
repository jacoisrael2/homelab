"""expand expense categories with grouping

Revision ID: 0018
Revises: 0017
Create Date: 2026-04-15
"""
from alembic import op
import sqlalchemy as sa

revision = '0018'
down_revision = '0017'
branch_labels = None
depends_on = None


def upgrade():
    # Add group_name and sort_order columns
    op.add_column('expense_categories', sa.Column('group_name', sa.String(50), nullable=True))
    op.add_column('expense_categories', sa.Column('sort_order', sa.Integer(), nullable=True, server_default='0'))

    conn = op.get_bind()

    # Update existing 7 categories with group info and sort_order
    existing_updates = [
        # (id, group_name, sort_order, new_color)
        (1,  'Alimentação', 10,  '#f59e0b'),  # Food
        (2,  'Transporte',  30,  '#3b82f6'),  # Transport
        (3,  'Hospedagem',  20,  '#8b5cf6'),  # Accommodation
        (4,  'Passeios',    50,  '#10b981'),  # Activities
        (5,  'Compras',     60,  '#f43f5e'),  # Shopping
        (6,  'Outros',      90,  '#ef4444'),  # Emergency
        (7,  'Transporte',  25,  '#0ea5e9'),  # Flights
    ]
    for cat_id, group, order, color in existing_updates:
        conn.execute(sa.text(
            "UPDATE expense_categories SET group_name=:g, sort_order=:o, color=:c WHERE id=:id"
        ), {"g": group, "o": order, "c": color, "id": cat_id})

    # Insert new categories
    new_categories = [
        # Alimentação
        ('Supermercado',    '🛒',  '#16a34a', True, 'Alimentação', 11),
        ('Café / Lanche',   '☕',  '#d97706', True, 'Alimentação', 12),
        ('Piquenique',      '🧺',  '#65a30d', True, 'Alimentação', 13),
        ('Água / Bebida',   '💧',  '#0284c7', True, 'Alimentação', 14),
        # Transporte
        ('Trem / Metro',    '🚆',  '#7c3aed', True, 'Transporte',  31),
        ('Ônibus',          '🚌',  '#9333ea', True, 'Transporte',  32),
        ('Táxi / Uber',     '🚕',  '#ca8a04', True, 'Transporte',  33),
        ('Combustível',     '⛽',  '#dc2626', True, 'Transporte',  34),
        ('Estacionamento',  '🅿️', '#64748b', True, 'Transporte',  35),
        # Passeios
        ('Museu / Ingresso','🏛️', '#0d9488', True, 'Passeios',    51),
        # Compras
        ('Lembrança',       '🎁',  '#ec4899', True, 'Compras',     61),
        # Serviços
        ('Lavanderia',      '👕',  '#0891b2', True, 'Serviços',    70),
        ('Internet / Chip', '📱',  '#2563eb', True, 'Serviços',    71),
        ('Seguro Viagem',   '🛡️', '#16a34a', True, 'Serviços',    72),
        # Saúde
        ('Farmácia',        '💊',  '#dc2626', True, 'Saúde',       80),
        # Outros
        ('Gorjeta',         '🤝',  '#059669', True, 'Outros',      91),
        ('Taxa / Câmbio',   '🏧',  '#64748b', True, 'Outros',      92),
        ('Outros',          '📦',  '#6b7280', True, 'Outros',      99),
    ]

    for name, icon, color, is_default, group, order in new_categories:
        conn.execute(sa.text(
            """INSERT INTO expense_categories (name, icon, color, is_default, group_name, sort_order)
               VALUES (:name, :icon, :color, :is_default, :group_name, :sort_order)"""
        ), {
            "name": name, "icon": icon, "color": color,
            "is_default": is_default, "group_name": group, "sort_order": order,
        })


def downgrade():
    # Remove new categories (ids > 7) and drop added columns
    conn = op.get_bind()
    conn.execute(sa.text("DELETE FROM expense_categories WHERE id > 7"))
    conn.execute(sa.text("UPDATE expense_categories SET group_name=NULL, sort_order=0"))
    op.drop_column('expense_categories', 'sort_order')
    op.drop_column('expense_categories', 'group_name')
