"""Lab 4: публикация событий через PG NOTIFY."""
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession


async def notify_review_created(session: AsyncSession, review_id: int) -> None:
    """Ставит NOTIFY в очередь — сработает при следующем COMMIT.

    Вызывать внутри транзакции, до commit(). Если вызвать после commit(),
    NOTIFY уйдёт в следующей (пустой) транзакции — тоже сработает, но
    менее атомарно по отношению к INSERT.
    """
    await session.execute(
        text("SELECT pg_notify('review_created', :payload)"),
        {"payload": str(review_id)},
    )