from functools import lru_cache
from collections.abc import AsyncGenerator

from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from src.config import get_settings


@lru_cache
def get_engine():
    settings = get_settings()
    return create_async_engine(settings.database_url, pool_pre_ping=True)


@lru_cache
def get_sessionmaker():
    return async_sessionmaker(get_engine(), expire_on_commit=False)


async def get_db() -> AsyncGenerator[AsyncSession, None]:
    async_session_local = get_sessionmaker()
    async with async_session_local() as session:
        yield session


def reset_database_cache() -> None:
    get_engine.cache_clear()
    get_sessionmaker.cache_clear()
