"""Lab 4: worker слушает PG NOTIFY и обрабатывает отзывы."""
import asyncio
import json
import logging
import os

import asyncpg

from worker.sentiment import classify

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(name)s %(message)s",
)
log = logging.getLogger("worker")

PG_DSN = os.getenv("PG_DSN", "postgresql://postgres:postgres@localhost:5432/reviews")


async def process_review(pool: asyncpg.Pool, review_id: int) -> None:
    async with pool.acquire() as conn:
        review = await conn.fetchrow(
            "SELECT id, text, processed FROM reviews WHERE id = $1", review_id
        )
        if not review:
            log.warning("Review %s not found", review_id)
            return
        if review["processed"]:
            log.info("Review %s already processed, skip", review_id)
            return

        sentiment, confidence, topics = classify(review["text"])

        async with conn.transaction():
            await conn.execute(
                """
                INSERT INTO analysis_results (review_id, sentiment, confidence, topics)
                VALUES ($1, $2, $3, $4::jsonb)
                ON CONFLICT (review_id) DO NOTHING
                """,
                review_id, sentiment, confidence, json.dumps(topics),
            )
            await conn.execute(
                "UPDATE reviews SET processed = TRUE WHERE id = $1", review_id
            )

    log.info("Processed review %s: %s (confidence=%.2f)", review_id, sentiment, confidence)


async def main() -> None:
    pool = await asyncpg.create_pool(PG_DSN, min_size=1, max_size=5)
    listener = await asyncpg.connect(PG_DSN)

    async def on_notify(conn, pid, channel, payload):
        log.info("NOTIFY %s payload=%s", channel, payload)
        try:
            review_id = int(payload)
        except ValueError:
            log.error("Bad payload: %r", payload)
            return
        try:
            await process_review(pool, review_id)
        except Exception:
            log.exception("Error processing review %s", review_id)

    await listener.add_listener("review_created", on_notify)
    log.info("Worker listening on 'review_created'")

    try:
        while True:
            await asyncio.sleep(3600)
    finally:
        await listener.close()
        await pool.close()


if __name__ == "__main__":
    asyncio.run(main())