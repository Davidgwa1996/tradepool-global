"""Add structured import and export routing without losing existing customer records.
Revision ID: cb20261011b
Revises: cb20261011
"""
from alembic import op
import sqlalchemy as sa
revision='cb20261011b'
down_revision='cb20261011'
branch_labels=None
depends_on=None

def upgrade():
    op.add_column('trade_interests',sa.Column('route_details',sa.JSON(),nullable=False,server_default=sa.text("'{}'")))
    op.add_column('trade_pools',sa.Column('route_details',sa.JSON(),nullable=False,server_default=sa.text("'{}'")))

def downgrade():
    op.drop_column('trade_pools','route_details')
    op.drop_column('trade_interests','route_details')
