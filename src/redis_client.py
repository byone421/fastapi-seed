from functools import lru_cache

from redis.asyncio import Redis

from src.config import get_settings


@lru_cache
def get_redis() -> Redis:
    settings = get_settings()
    return Redis.from_url(
        settings.redis_url,
        decode_responses=True,
        protocol=settings.redis_protocol,
    )


def reset_redis_cache() -> None:
    get_redis.cache_clear()
