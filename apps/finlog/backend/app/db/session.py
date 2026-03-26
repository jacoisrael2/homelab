"""
Database - Async SQLAlchemy session
"""
from typing import AsyncGenerator

from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.orm import DeclarativeBase

from app.core.config import settings

engine = create_async_engine(
    settings.DATABASE_URL,
    echo=settings.ENVIRONMENT == "development",
    pool_size=10,
    max_overflow=20,
    pool_pre_ping=True,
)

AsyncSessionLocal = async_sessionmaker(
    engine,
    class_=AsyncSession,
    expire_on_commit=False,
)


class Base(DeclarativeBase):
    pass


async def init_db():
    """Create all tables on startup."""
    from app.models import user, transaction, category, investment, debt  # noqa - registers models
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)


async def migrate_db():
    """Add new columns to existing tables (idempotent via IF NOT EXISTS)."""
    migrations = [
        "ALTER TABLE transactions ADD COLUMN IF NOT EXISTS source_name VARCHAR(200)",
        "ALTER TABLE transactions ADD COLUMN IF NOT EXISTS source_document VARCHAR(30)",
        "ALTER TABLE transactions ADD COLUMN IF NOT EXISTS source_type VARCHAR(20)",
        "ALTER TABLE transactions ADD COLUMN IF NOT EXISTS payment_type VARCHAR(20)",
        "ALTER TABLE debts ADD COLUMN IF NOT EXISTS variability VARCHAR(20) DEFAULT 'fixed'",
    ]
    async with engine.begin() as conn:
        for stmt in migrations:
            await conn.execute(text(stmt))


async def get_db() -> AsyncGenerator[AsyncSession, None]:
    async with AsyncSessionLocal() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise
        finally:
            await session.close()
