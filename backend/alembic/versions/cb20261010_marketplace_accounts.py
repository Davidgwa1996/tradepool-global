"""Replace fictional simulator tables with account-bound non-financial marketplace.

Revision ID: cb20261010
Revises: be00cd9625ff
"""
from alembic import op
import sqlalchemy as sa
revision='cb20261010'
down_revision='be00cd9625ff'
branch_labels=None
depends_on=None

def upgrade():
    # Explicitly remove all previous fictional simulator data; backup first.
    op.drop_table('demo_journey_events')
    op.drop_table('demo_journeys')
    op.drop_table('demo_intents')
    op.drop_table('demo_feedback')
    op.drop_table('pools')
    op.create_table('accounts',
        sa.Column('id',sa.Integer(),primary_key=True),
        sa.Column('email',sa.String(240),nullable=False,unique=True),
        sa.Column('password_hash',sa.String(250),nullable=False),
        sa.Column('display_name',sa.String(120),nullable=False),
        sa.Column('business_name',sa.String(180),nullable=False),
        sa.Column('business_type',sa.String(50),nullable=False),
        sa.Column('home_city',sa.String(100),nullable=False),
        sa.Column('role',sa.String(16),nullable=False),
        sa.Column('verification',sa.String(40),nullable=False),
        sa.Column('created_at',sa.DateTime(timezone=True),nullable=False))
    op.create_index('ix_accounts_email','accounts',['email'],unique=True)
    op.create_table('auth_sessions',
        sa.Column('id',sa.Integer(),primary_key=True),
        sa.Column('account_id',sa.Integer(),sa.ForeignKey('accounts.id',ondelete='CASCADE'),nullable=False),
        sa.Column('token_hash',sa.String(64),nullable=False,unique=True),
        sa.Column('expires_at',sa.DateTime(timezone=True),nullable=False),
        sa.Column('created_at',sa.DateTime(timezone=True),nullable=False))
    op.create_index('ix_auth_sessions_account_id','auth_sessions',['account_id'])
    op.create_table('trade_interests',
        sa.Column('id',sa.Integer(),primary_key=True),
        sa.Column('owner_id',sa.Integer(),sa.ForeignKey('accounts.id',ondelete='CASCADE'),nullable=False),
        sa.Column('reference',sa.String(45),nullable=False,unique=True),
        sa.Column('route',sa.String(30),nullable=False),
        sa.Column('category_slug',sa.String(100),nullable=False),
        sa.Column('product_slug',sa.String(120),nullable=False),
        sa.Column('other_description',sa.String(500),nullable=False),
        sa.Column('funding_mode',sa.String(20),nullable=False),
        sa.Column('total_budget_kes',sa.Integer(),nullable=False),
        sa.Column('self_funds_kes',sa.Integer(),nullable=False),
        sa.Column('destination',sa.String(100),nullable=False),
        sa.Column('status',sa.String(50),nullable=False),
        sa.Column('created_at',sa.DateTime(timezone=True),nullable=False))
    op.create_index('ix_trade_interests_owner_id','trade_interests',['owner_id'])
    op.create_table('trade_pools',
        sa.Column('id',sa.Integer(),primary_key=True),
        sa.Column('creator_id',sa.Integer(),sa.ForeignKey('accounts.id',ondelete='RESTRICT'),nullable=False),
        sa.Column('reference',sa.String(45),nullable=False,unique=True),
        sa.Column('route',sa.String(30),nullable=False),
        sa.Column('category_slug',sa.String(100),nullable=False),
        sa.Column('product_slug',sa.String(120),nullable=False),
        sa.Column('other_description',sa.String(500),nullable=False),
        sa.Column('destination',sa.String(100),nullable=False),
        sa.Column('target_kes',sa.Integer(),nullable=False),
        sa.Column('minimum_kes',sa.Integer(),nullable=False),
        sa.Column('status',sa.String(40),nullable=False),
        sa.Column('created_at',sa.DateTime(timezone=True),nullable=False))
    op.create_index('ix_trade_pools_creator_id','trade_pools',['creator_id'])
    op.create_table('pool_memberships',
        sa.Column('id',sa.Integer(),primary_key=True),
        sa.Column('pool_id',sa.Integer(),sa.ForeignKey('trade_pools.id',ondelete='CASCADE'),nullable=False),
        sa.Column('account_id',sa.Integer(),sa.ForeignKey('accounts.id',ondelete='CASCADE'),nullable=False),
        sa.Column('proposed_kes',sa.Integer(),nullable=False),
        sa.Column('status',sa.String(40),nullable=False),
        sa.Column('created_at',sa.DateTime(timezone=True),nullable=False),
        sa.UniqueConstraint('pool_id','account_id',name='uq_member_pool'))
    op.create_index('ix_pool_memberships_pool_id','pool_memberships',['pool_id'])
    op.create_index('ix_pool_memberships_account_id','pool_memberships',['account_id'])

def downgrade():
    raise RuntimeError('Downgrade is intentionally unavailable because simulator data has been removed.')
