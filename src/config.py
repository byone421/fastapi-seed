from functools import lru_cache
import os
from pathlib import Path
from typing import Literal

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "fastapi-seed"
    debug: bool = False
    app_env: Literal["dev", "test", "prod"] = "dev"

    database_url_dev: str = "mysql+asyncmy://root:root@127.0.0.1:3306/demo?charset=utf8mb4"
    database_url_test: str = "mysql+asyncmy://root:root@127.0.0.1:3306/demo?charset=utf8mb4"
    database_url_prod: str = "mysql+asyncmy://root:root@127.0.0.1:3306/demo?charset=utf8mb4"

    redis_url_dev: str = "redis://127.0.0.1:6379/0"
    redis_url_test: str = "redis://127.0.0.1:6379/0"
    redis_url_prod: str = "redis://127.0.0.1:6379/0"
    redis_protocol: int = 3
    token_expire_seconds: int = 24 * 60 * 60

    log_level: str = "INFO"
    log_dir: str = "logs"
    log_file: str = "app.log"

    model_config = SettingsConfigDict(
        env_file=os.getenv("ENV_FILE", ".env"),
        env_file_encoding="utf-8",
        extra="ignore",
    )

    @property
    def database_url(self) -> str:
        return {
            "dev": self.database_url_dev,
            "test": self.database_url_test,
            "prod": self.database_url_prod,
        }[self.app_env]

    @property
    def redis_url(self) -> str:
        return {
            "dev": self.redis_url_dev,
            "test": self.redis_url_test,
            "prod": self.redis_url_prod,
        }[self.app_env]

    @property
    def log_path(self) -> Path:
        return Path(self.log_dir) / self.log_file


@lru_cache
def get_settings() -> Settings:
    return Settings(_env_file=os.getenv("ENV_FILE", ".env"))


def reset_settings_cache() -> None:
    get_settings.cache_clear()
