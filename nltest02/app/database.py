from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker
from app.config import settings

engine = create_async_engine(settings.DATABASE_URL, echo=False)
async_session_factory = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)


async def get_db() -> AsyncSession:
    async with async_session_factory() as session:
        yield session
"""Stub — database connection. Will be replaced with real SQLAlchemy async engine."""


class AsyncSession:
    """Stub for SQLAlchemy AsyncSession."""
    async def close(self):
        pass


async def get_db():
    """Stub async generator for DB session."""
    yield AsyncSession()
