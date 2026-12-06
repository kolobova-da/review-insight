"""Lab 6/7: загрузка секретов из Vault для ABAC-сервиса."""
import logging

import hvac

from app.config import settings

logger = logging.getLogger(__name__)


def load_secrets_from_vault() -> None:
    if not settings.vault_addr or not settings.vault_token:
        logger.info("Vault не сконфигурирован — используем значения по умолчанию")
        return

    client = hvac.Client(url=settings.vault_addr, token=settings.vault_token)
    if not client.is_authenticated():
        raise RuntimeError("Vault: не удалось аутентифицироваться")

    try:
        kv = client.secrets.kv.v2.read_secret_version(path=settings.vault_secret_path)
    except hvac.exceptions.InvalidPath:
        logger.warning("Vault: секрет %s не найден", settings.vault_secret_path)
        return

    data = kv["data"]["data"]
    if "database_url" in data:
        settings.database_url = data["database_url"]
        logger.info("Vault: database_url загружен из %s", settings.vault_secret_path)