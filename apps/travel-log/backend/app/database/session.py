from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from sqlalchemy.orm import DeclarativeBase
from app.config import settings

# create_async_engine: async-native engine using asyncpg driver.
# Why async? FastAPI is built on asyncio — using a sync driver would block the
# event loop and kill concurrency. asyncpg is one of the fastest PG drivers available.
engine = create_async_engine(
    settings.database_url,
    echo=False,        # Set True for SQL query logging during development
    pool_size=5,
    max_overflow=10,
)

# async_sessionmaker: factory that produces AsyncSession objects.
# expire_on_commit=False: keeps ORM objects usable after commit (important for
# returning data in the same request that committed it).
AsyncSessionLocal = async_sessionmaker(
    engine,
    class_=AsyncSession,
    expire_on_commit=False,
)


class Base(DeclarativeBase):
    """All SQLAlchemy models inherit from this Base."""
    pass


async def get_db():
    """
    FastAPI dependency — yields an AsyncSession for each request.
    Commits on success, rolls back on any exception.
    """
    async with AsyncSessionLocal() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise
