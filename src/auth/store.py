from src.config import get_settings
from src.redis_client import get_redis


class TokenStore:
    key_prefix = "auth:token:"

    def _key(self, token: str) -> str:
        return f"{self.key_prefix}{token}"

    async def save(self, token: str, user_id: int) -> None:
        settings = get_settings()
        redis = get_redis()
        await redis.set(self._key(token), str(user_id), ex=settings.token_expire_seconds)

    async def get_user_id(self, token: str) -> int | None:
        redis = get_redis()
        value = await redis.get(self._key(token))
        return int(value) if value is not None else None


token_store = TokenStore()
