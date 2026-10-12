"""TradePool application models. No financial custody or banking credentials."""
from datetime import datetime, timezone
from sqlalchemy import Boolean, DateTime, ForeignKey, Integer, JSON, String, Text, UniqueConstraint, LargeBinary
from sqlalchemy.orm import Mapped, mapped_column, relationship
from .db import Base

def now(): return datetime.now(timezone.utc)

class Category(Base):
    __tablename__ = 'categories'
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    slug: Mapped[str] = mapped_column(String(100), unique=True, index=True)
    name: Mapped[str] = mapped_column(String(160))
    icon: Mapped[str] = mapped_column(String(60), default='package')
    description: Mapped[str] = mapped_column(Text, default='')
    regulated: Mapped[bool] = mapped_column(Boolean, default=False)
    sort_order: Mapped[int] = mapped_column(Integer, default=0)
    products: Mapped[list['Product']] = relationship(back_populates='category', cascade='all, delete-orphan')

class Product(Base):
    __tablename__ = 'products'
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    category_id: Mapped[int] = mapped_column(ForeignKey('categories.id'), index=True)
    slug: Mapped[str] = mapped_column(String(120), index=True)
    name: Mapped[str] = mapped_column(String(200))
    unit: Mapped[str] = mapped_column(String(40), default='pieces')
    specifications: Mapped[list] = mapped_column(JSON, default=list)
    category: Mapped['Category'] = relationship(back_populates='products')

class Account(Base):
    __tablename__ = 'accounts'
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    email: Mapped[str] = mapped_column(String(240), unique=True, nullable=False, index=True)
    password_hash: Mapped[str] = mapped_column(String(250), nullable=False)
    display_name: Mapped[str] = mapped_column(String(120), nullable=False)
    business_name: Mapped[str] = mapped_column(String(180), nullable=False)
    business_type: Mapped[str] = mapped_column(String(50), nullable=False, default='Trader')
    home_city: Mapped[str] = mapped_column(String(100), default='Nairobi')
    role: Mapped[str] = mapped_column(String(16), nullable=False, default='member')
    verification: Mapped[str] = mapped_column(String(40), nullable=False, default='UNVERIFIED')
    status: Mapped[str] = mapped_column(String(24), nullable=False, default='ACTIVE')
    closed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    updated_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=now)

class AuthSession(Base):
    __tablename__ = 'auth_sessions'
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    account_id: Mapped[int] = mapped_column(ForeignKey('accounts.id', ondelete='CASCADE'), index=True)
    token_hash: Mapped[str] = mapped_column(String(64), nullable=False, unique=True)
    expires_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=now)

class TradeInterest(Base):
    __tablename__ = 'trade_interests'
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    owner_id: Mapped[int] = mapped_column(ForeignKey('accounts.id', ondelete='CASCADE'), index=True)
    reference: Mapped[str] = mapped_column(String(45), unique=True, nullable=False)
    route: Mapped[str] = mapped_column(String(30), nullable=False)
    category_slug: Mapped[str] = mapped_column(String(100), nullable=False)
    product_slug: Mapped[str] = mapped_column(String(120), nullable=False)
    other_description: Mapped[str] = mapped_column(String(500), default='')
    funding_mode: Mapped[str] = mapped_column(String(20), nullable=False)
    total_budget_kes: Mapped[int] = mapped_column(Integer, nullable=False)
    self_funds_kes: Mapped[int] = mapped_column(Integer, nullable=False)
    destination: Mapped[str] = mapped_column(String(100), nullable=False)
    route_details: Mapped[dict] = mapped_column(JSON, nullable=False, default=dict)
    status: Mapped[str] = mapped_column(String(50), nullable=False, default='AWAITING_ELIGIBILITY_REVIEW')
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=now)

class TradePool(Base):
    __tablename__ = 'trade_pools'
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    creator_id: Mapped[int] = mapped_column(ForeignKey('accounts.id', ondelete='RESTRICT'), index=True)
    reference: Mapped[str] = mapped_column(String(45), unique=True, nullable=False)
    route: Mapped[str] = mapped_column(String(30), nullable=False)
    category_slug: Mapped[str] = mapped_column(String(100), nullable=False)
    product_slug: Mapped[str] = mapped_column(String(120), nullable=False)
    other_description: Mapped[str] = mapped_column(String(500), default='')
    destination: Mapped[str] = mapped_column(String(100), nullable=False)
    route_details: Mapped[dict] = mapped_column(JSON, nullable=False, default=dict)
    target_kes: Mapped[int] = mapped_column(Integer, nullable=False)
    minimum_kes: Mapped[int] = mapped_column(Integer, nullable=False)
    application_limit: Mapped[int] = mapped_column(Integer, nullable=False, default=20, server_default='20')
    revision: Mapped[int] = mapped_column(Integer, nullable=False, default=1, server_default='1')
    updated_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    reviewed_by: Mapped[int | None] = mapped_column(Integer, nullable=True)
    status: Mapped[str] = mapped_column(String(40), nullable=False, default='PENDING_REVIEW')
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=now)

class PoolMembership(Base):
    __tablename__ = 'pool_memberships'
    __table_args__ = (UniqueConstraint('pool_id','account_id',name='uq_member_pool'),)
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    pool_id: Mapped[int] = mapped_column(ForeignKey('trade_pools.id', ondelete='CASCADE'), index=True)
    account_id: Mapped[int] = mapped_column(ForeignKey('accounts.id', ondelete='CASCADE'), index=True)
    proposed_kes: Mapped[int] = mapped_column(Integer, nullable=False)
    status: Mapped[str] = mapped_column(String(40), nullable=False, default='PENDING_ELIGIBILITY')
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=now)


class AuthAttempt(Base):
    """Short-lived anti-automation record; never stores submitted passwords or raw IP addresses."""
    __tablename__ = 'auth_attempts'
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    scope: Mapped[str] = mapped_column(String(20), nullable=False, index=True)
    identifier_hash: Mapped[str] = mapped_column(String(64), nullable=False, index=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=now, index=True)

class AuditEvent(Base):
    __tablename__ = 'audit_events'
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    actor_id: Mapped[int | None] = mapped_column(Integer, nullable=True, index=True)
    action: Mapped[str] = mapped_column(String(80), nullable=False, index=True)
    target: Mapped[str] = mapped_column(String(180), nullable=False)
    recorded_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=now)

class Notification(Base):
    __tablename__ = 'notifications'
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    account_id: Mapped[int] = mapped_column(ForeignKey('accounts.id', ondelete='CASCADE'), nullable=False, index=True)
    title: Mapped[str] = mapped_column(String(150), nullable=False)
    message: Mapped[str] = mapped_column(String(500), nullable=False)
    read: Mapped[bool] = mapped_column(Boolean, default=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=now)

class MediaAsset(Base):
    __tablename__ = 'media_assets'
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    filename: Mapped[str] = mapped_column(String(120), nullable=False)
    mime: Mapped[str] = mapped_column(String(40), nullable=False)
    content: Mapped[bytes] = mapped_column(LargeBinary, nullable=False)
    created_by: Mapped[int] = mapped_column(Integer, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=now)

class SiteSection(Base):
    __tablename__ = 'site_sections'
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    title: Mapped[str] = mapped_column(String(160), nullable=False)
    body: Mapped[str] = mapped_column(Text, nullable=False)
    media_id: Mapped[int | None] = mapped_column(ForeignKey('media_assets.id',ondelete='SET NULL'),nullable=True)
    published: Mapped[bool] = mapped_column(Boolean, default=False)
    sort_order: Mapped[int] = mapped_column(Integer, default=0)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=now)
