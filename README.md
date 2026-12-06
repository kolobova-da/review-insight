# Review Insight

Система интеллектуального анализа отзывов клиентов. Учебный проект — 5 лабораторных работ.

## Стек

Python 3.12 · FastAPI · SQLAlchemy 2 (async) · PostgreSQL 16 · Flyway · HashiCorp Vault · Docker Compose

## Быстрый старт

```bash
cp .env.example .env
docker compose up -d --build
```

- **API:** http://localhost:8000/docs
- **ABAC-сервис:** http://localhost:8001/docs
- **Vault (dev):** http://localhost:8200

## Лабораторные работы

| №     | Задание                                 | Где смотреть                                                                                                                                                                                                    |
| ----- | --------------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **3** | Миграции БД (Flyway)                    | [`migrations/reviews/V1__initial_schema.sql`](migrations/reviews/V1__initial_schema.sql), [`V2__indices.sql`](migrations/reviews/V2__indices.sql), сервис `flyway` в [`docker-compose.yml`](docker-compose.yml) |
| **4** | Async взаимодействие (PG LISTEN/NOTIFY) | [`backend/app/events.py`](backend/app/events.py) (публикация), [`worker/worker/main.py`](worker/worker/main.py) (LISTEN-loop), [`worker/worker/sentiment.py`](worker/worker/sentiment.py) (обработчик)          |
| **5** | Документация + mermaid                  | [`docs/architecture.md`](docs/architecture.md) (3 схемы: ERD, sequence, deployment), [`docs/deployment.md`](docs/deployment.md), [`docs/user-guide.md`](docs/user-guide.md)                                     |
| **6** | Хранилище секретов (Vault)              | [`backend/app/secrets.py`](backend/app/secrets.py) (чтение), сервисы `vault` + `vault-init` в [`docker-compose.yml`](docker-compose.yml)                                                                        |
| **7** | ABAC (атрибутная модель доступа)        | Папка [`abac-service/`](abac-service/), миграции [`migrations/abac/`](migrations/abac/), правила в таблице `policies` (JSONB). Описание: [`docs/abac.md`](docs/abac.md)                                         |

## Структура проекта

- `backend/` — FastAPI, CRUD продуктов и отзывов (порт 8000)
- `worker/` — фоновый обработчик (PG LISTEN/NOTIFY)
- `abac-service/` — сервис с ABAC-моделью (порт 8001)
- `migrations/` — Flyway-миграции (отдельно для `reviews` и `abac`)
- `docs/` — документация и схемы

## Документация

- [Архитектура (ERD, sequence, deployment)](docs/architecture.md)
- [Развёртывание](docs/deployment.md)
- [Руководство пользователя](docs/user-guide.md)
- [Описание ABAC-модели](docs/abac.md)
