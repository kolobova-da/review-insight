import logging

from pydantic_settings import BaseSettings, SettingsConfigDict

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(name)s %(message)s",
)


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    app_name: str = "ABAC Service"
    database_url: str = "postgresql+asyncpg://postgres:postgres@localhost:5432/abac"

    vault_addr: str | None = None
    vault_token: str | None = None
    vault_secret_path: str = "abac"


settings = Settings()