"""Lab 6: загрузка секретов из HashiCorp Vault."""
import logging

import hvac

from app.config import settings

logger = logging.getLogger(__name__)


def load_secrets_from_vault() -> None:
    """Читает секреты из Vault и переопределяет настройки приложения.

    Если Vault не сконфигурирован (нет VAULT_ADDR/VAULT_TOKEN) — работаем
    на значениях по умолчанию из config.py (для локальной разработки).
    """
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
    logger.info("Vault: загружено секретов: %d", len(data))