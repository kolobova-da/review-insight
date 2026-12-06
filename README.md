# Review Insight

Система интеллектуального анализа отзывов клиентов.

## Стек

Python 3.12 · FastAPI · SQLAlchemy 2 (async) · PostgreSQL 16 · Flyway · Docker Compose

## Быстрый старт

```bash
cp .env.example .env
docker compose up -d --build
```

- **API:** http://localhost:8000/docs
- **ABAC:** http://localhost:8001/docs
- **Postgres:** `localhost:5432`, БД `reviews`

## Компоненты

| Папка | Назначение |
|---|---|
| `backend/` | FastAPI, CRUD продуктов и отзывов (порт 8000) |
| `worker/` | Фоновый обработчик событий PG LISTEN/NOTIFY (Lab 4) |
| `abac-service/` | Сервис с ABAC-моделью доступа (Lab 7, порт 8001) |
| `migrations/` | Flyway-миграции схемы БД |
| `docs/` | Документация |

## Документация

- [Архитектура (ERD, sequence, deployment)](docs/architecture.md)
- [Развёртывание](docs/deployment.md)
- [Руководство пользователя](docs/user-guide.md)

## Лабораторные работы

| № | Задание | Где искать |
|---|---|---|
| 3 | Система миграции БД (Flyway) | `migrations/V1__*.sql`, `migrations/V2__*.sql`, сервис `flyway` в `docker-compose.yml` |
| 4 | Асинхронное взаимодействие (PG LISTEN/NOTIFY) | ✅ `backend/app/events.py`, `worker/worker/main.py`, `worker/worker/sentiment.py` — `pg_notify('review_created', ...)` → LISTEN в worker → запись в `analysis_results` |
| 5 | Документация + mermaid | ✅ `docs/architecture.md`, `docs/deployment.md`, `docs/user-guide.md` (этот файл) |
| 6 | Хранилище секретов (Vault) | 🟡 в работе — `backend/app/secrets.py`, сервисы `vault` в `docker-compose.yml` |
| 7 | ABAC | 🟡 в работе — `abac-service/` |

## Структура проекта

```
review-insight/
├── backend/            # FastAPI-приложение
├── worker/             # PG LISTEN/NOTIFY consumer
├── abac-service/       # ABAC-сервис
├── migrations/         # Flyway миграции
├── docs/               # документация
└── docker-compose.yml
```