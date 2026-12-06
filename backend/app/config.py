from pydantic_settings import BaseSettings, SettingsConfigDict
import logging

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(name)s %(message)s",
)

class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    app_name: str = "Review Insight API"
    database_url: str = "postgresql+asyncpg://postgres:postgres@localhost:5432/reviews"

    # Поля под Lab 6 (Vault) — заполнятся, когда будем её делать
    vault_addr: str | None = None
    vault_token: str | None = None
    vault_secret_path: str = "review-insight"


settings = Settings()