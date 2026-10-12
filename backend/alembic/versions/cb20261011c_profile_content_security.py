"""Member lifecycle, editor content and security audit foundations.
Revision ID: cb20261011c
Revises: cb20261011b
"""
from alembic import op
import sqlalchemy as sa
revision='cb20261011c'
down_revision='cb20261011b'
branch_labels=None
depends_on=None

def upgrade():
    op.add_column('accounts',sa.Column('status',sa.String(24),nullable=False,server_default='ACTIVE'))
    op.add_column('accounts',sa.Column('closed_at',sa.DateTime(timezone=True)))
    op.add_column('accounts',sa.Column('updated_at',sa.DateTime(timezone=True)))
    op.create_table('auth_attempts',sa.Column('id',sa.Integer,primary_key=True),sa.Column('scope',sa.String(20),nullable=False),sa.Column('identifier_hash',sa.String(64),nullable=False),sa.Column('created_at',sa.DateTime(timezone=True),nullable=False))
    op.create_index('ix_auth_attempts_scope','auth_attempts',['scope'])
    op.create_index('ix_auth_attempts_identifier_hash','auth_attempts',['identifier_hash'])
    op.create_index('ix_auth_attempts_created_at','auth_attempts',['created_at'])
    op.create_table('audit_events',sa.Column('id',sa.Integer,primary_key=True),sa.Column('actor_id',sa.Integer),sa.Column('action',sa.String(80),nullable=False),sa.Column('target',sa.String(180),nullable=False),sa.Column('recorded_at',sa.DateTime(timezone=True),nullable=False))
    op.create_index('ix_audit_events_actor_id','audit_events',['actor_id'])
    op.create_index('ix_audit_events_action','audit_events',['action'])
    op.create_table('notifications',sa.Column('id',sa.Integer,primary_key=True),sa.Column('account_id',sa.Integer,sa.ForeignKey('accounts.id',ondelete='CASCADE'),nullable=False),sa.Column('title',sa.String(150),nullable=False),sa.Column('message',sa.String(500),nullable=False),sa.Column('read',sa.Boolean,nullable=False,server_default=sa.false()),sa.Column('created_at',sa.DateTime(timezone=True),nullable=False))
    op.create_index('ix_notifications_account_id','notifications',['account_id'])
    op.create_table('media_assets',sa.Column('id',sa.Integer,primary_key=True),sa.Column('filename',sa.String(120),nullable=False),sa.Column('mime',sa.String(40),nullable=False),sa.Column('content',sa.LargeBinary,nullable=False),sa.Column('created_by',sa.Integer,nullable=False),sa.Column('created_at',sa.DateTime(timezone=True),nullable=False))
    op.create_table('site_sections',sa.Column('id',sa.Integer,primary_key=True),sa.Column('title',sa.String(160),nullable=False),sa.Column('body',sa.Text,nullable=False),sa.Column('media_id',sa.Integer,sa.ForeignKey('media_assets.id',ondelete='SET NULL')),sa.Column('published',sa.Boolean,nullable=False,server_default=sa.false()),sa.Column('sort_order',sa.Integer,nullable=False,server_default='0'),sa.Column('created_at',sa.DateTime(timezone=True),nullable=False))

def downgrade():
    op.drop_table('site_sections');op.drop_table('media_assets');op.drop_index('ix_notifications_account_id');op.drop_table('notifications');op.drop_index('ix_audit_events_action');op.drop_index('ix_audit_events_actor_id');op.drop_table('audit_events');op.drop_index('ix_auth_attempts_created_at');op.drop_index('ix_auth_attempts_identifier_hash');op.drop_index('ix_auth_attempts_scope');op.drop_table('auth_attempts');op.drop_column('accounts','updated_at');op.drop_column('accounts','closed_at');op.drop_column('accounts','status')
