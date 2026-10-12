"""Owner workspaces and safe concurrent pool edits.

Revision ID: cb20261012
Revises: cb20261011c
"""
from alembic import op
import sqlalchemy as sa
revision='cb20261012'
down_revision='cb20261011c'
branch_labels=None
depends_on=None

def upgrade():
    op.add_column('trade_pools',sa.Column('revision',sa.Integer(),nullable=False,server_default='1'))
    op.add_column('trade_pools',sa.Column('updated_at',sa.DateTime(timezone=True),nullable=True))
    op.add_column('trade_pools',sa.Column('reviewed_by',sa.Integer(),nullable=True))

def downgrade():
    op.drop_column('trade_pools','reviewed_by')
    op.drop_column('trade_pools','updated_at')
    op.drop_column('trade_pools','revision')
