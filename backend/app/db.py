"""Database connection and session management. Production requires explicit PostgreSQL."""
import os
from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker


def database_url():
    production=os.getenv('APP_ENV','development').lower()=='production'
    value=os.getenv("DATABASE_URL")
    if production:
        if not value or not value.startswith(('postgresql://','postgres://','postgresql+psycopg://')):
            raise RuntimeError('APP_ENV=production requires an explicit PostgreSQL DATABASE_URL')
        if len(os.getenv('RATE_LIMIT_PEPPER',''))<32:
            raise RuntimeError('Production requires a unique RATE_LIMIT_PEPPER with at least 32 characters')
    value=value or "sqlite:///./tradepool_demo.db"
    if value.startswith("postgres://"):
        return "postgresql+psycopg://" + value[len("postgres://"):]
    if value.startswith("postgresql://"):
        return "postgresql+psycopg://" + value[len("postgresql://"):]
    return value

class Base(DeclarativeBase):
    pass

url = database_url()
engine = create_engine(url, pool_pre_ping=True,
    **({'connect_args':{'check_same_thread':False}} if url.startswith('sqlite')
       else {'pool_size':5,'max_overflow':10,'pool_recycle':1800,'pool_timeout':30}))
SessionLocal = sessionmaker(bind=engine, autocommit=False, autoflush=False)

def get_db():
    session = SessionLocal()
    try:
        yield session
    finally:
        session.close()
