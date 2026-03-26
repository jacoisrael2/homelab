from pydantic_settings import BaseSettings
from typing import List


class Settings(BaseSettings):
    # Database — injected via K8s secret as DATABASE_URL env var
    database_url: str = "postgresql+asyncpg://travellog:travellog@postgres:5432/travellog"

    # Anthropic API key — used for AI food suggestions
    anthropic_api_key: str = ""

    # Exchange rate API — optional, falls back to open.er-api.com (no key needed)
    exchange_rate_api_key: str = ""
    # How many hours before cached rates are considered stale
    exchange_rate_cache_hours: int = 24

    # CORS — frontend origins allowed to call the API
    cors_origins: List[str] = [
        "http://localhost:3000",
        "https://travel-log.jaco.lab",
    ]

    class Config:
        env_file = ".env"


settings = Settings()
