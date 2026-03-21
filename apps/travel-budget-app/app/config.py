from functools import lru_cache
from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "Travel Budget & Itinerary Manager"
    app_env: str = Field(default="dev", alias="APP_ENV")
    app_host: str = Field(default="0.0.0.0", alias="APP_HOST")
    app_port: int = Field(default=8501, alias="APP_PORT")
    log_level: str = Field(default="INFO", alias="LOG_LEVEL")

    database_url: str = Field(
        default="postgresql+psycopg2://travel:travel@localhost:5432/travel_budget",
        alias="DATABASE_URL",
    )
    base_currency: str = Field(default="EUR", alias="BASE_CURRENCY")
    exchange_rate_api_key: str = Field(default="demo-key", alias="EXCHANGE_RATE_API_KEY")
    exchange_rate_api_url: str = Field(
        default="https://api.exchangerate.host/latest", alias="EXCHANGE_RATE_API_URL"
    )
    map_provider: str = Field(default="folium", alias="MAP_PROVIDER")
    streamlit_server_headless: bool = Field(default=True, alias="STREAMLIT_SERVER_HEADLESS")

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")


@lru_cache
def get_settings() -> Settings:
    return Settings()
