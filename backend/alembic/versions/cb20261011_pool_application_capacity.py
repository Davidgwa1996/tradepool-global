"""Add published pool application capacity without changing existing accounts or offers.

Revision ID: cb20261011
Revises: cb20261010
"""
from alembic import op
import sqlalchemy as sa
revision = "cb20261011"
down_revision = "cb20261010"
branch_labels = None
depends_on = None

def upgrade():
    op.add_column('trade_pools', sa.Column('application_limit', sa.Integer(), nullable=False, server_default='20'))

def downgrade():
    op.drop_column('trade_pools', 'application_limit')
