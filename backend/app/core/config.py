"""
Centralized application configuration.
Loaded once from environment variables / .env file via pydantic-settings.
"""
from functools import lru_cache
from typing import List
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    APP_NAME: str = "Echoes of the Unsaid"
    ENVIRONMENT: str = "development"
    SECRET_KEY: str = "insecure-dev-secret-change-me"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60
    ALGORITHM: str = "HS256"

    # MySQL
    DB_HOST: str = "localhost"
    DB_PORT: int = 3306
    DB_USER: str = "echoes_user"
    DB_PASSWORD: str = "change-me"
    DB_NAME: str = "echoes_of_the_unsaid"

    # LLM
    LLM_PROVIDER: str = "none"  # anthropic | openai | none
    LLM_API_KEY: str = ""
    LLM_MODEL: str = "claude-sonnet-4-6"

    CORS_ORIGINS: str = "http://localhost:5173"

    @property
    def SQLALCHEMY_DATABASE_URL(self) -> str:
        return (
            f"mysql+pymysql://{self.DB_USER}:{self.DB_PASSWORD}"
            f"@{self.DB_HOST}:{self.DB_PORT}/{self.DB_NAME}?charset=utf8mb4"
        )

    @property
    def cors_origin_list(self) -> List[str]:
        return [o.strip() for o in self.CORS_ORIGINS.split(",") if o.strip()]


@lru_cache
def get_settings() -> Settings:
    return Settings()
