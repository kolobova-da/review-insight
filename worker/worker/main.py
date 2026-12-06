"""Worker — PG LISTEN/NOTIFY consumer. Реализация будет в Лабораторной №4."""
import asyncio
import logging

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
log = logging.getLogger("worker")


async def main() -> None:
    log.info("Worker started (stub). Lab 4 will add LISTEN loop here.")
    while True:
        await asyncio.sleep(3600)


if __name__ == "__main__":
    asyncio.run(main())