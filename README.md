# Review Insight

Система анализа отзывов клиентов.

## Компоненты
- `backend/` — FastAPI, CRUD продуктов и отзывов (порт 8000)
- `worker/` — фоновый обработчик (Lab 4)
- `abac-service/` — сервис с ABAC-моделью (Lab 7, порт 8001)
- `migrations/` — миграции схемы БД (Flyway)
- `docs/` — документация (Lab 5)

## Запуск
```bash
cp .env.example .env
docker compose up -d --build