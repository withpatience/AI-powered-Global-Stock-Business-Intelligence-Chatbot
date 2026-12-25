from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "MarketMind AI API"
    environment: str = "development"
    allowed_origins: list[str] = ["http://localhost:3000", "http://127.0.0.1:5500", "http://localhost:5500"]
    market_data_api_key: str | None = None
    market_data_display_rights_confirmed: bool = False
    llm_api_key: str | None = None
    llm_base_url: str = "https://api.openai.com/v1"
    llm_model: str = "gpt-4o-mini"

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")


@lru_cache
def get_settings() -> Settings:
    return Settings()
