# Архитектура Review Insight

## Обзор

**Review Insight** — система анализа отзывов клиентов. Состоит из трёх приложений в одном репозитории, взаимодействующих через общую PostgreSQL и событийную шину (PG LISTEN/NOTIFY).

| Компонент       | Назначение                                           | Порт |
| --------------- | ---------------------------------------------------- | ---- |
| `backend/`      | FastAPI, CRUD продуктов и отзывов, публикует события | 8000 |
| `worker/`       | Фоновый обработчик, размечает отзывы по тональности  | —    |
| `abac-service/` | Сервис с атрибутной моделью доступа (Lab 7)          | 8001 |
| `postgres`      | Общая БД, Flyway-миграции                            | 5432 |

## Стек

- **Python 3.12**, FastAPI, SQLAlchemy 2 (async), asyncpg
- **PostgreSQL 16**
- **Flyway 10** — версионирование схемы БД
- **Docker Compose** — единая среда запуска
- **Hashicorp Vault** (Lab 6) — хранилище секретов

## Схема БД (ERD)

```mermaid
erDiagram
    PRODUCTS ||--o{ REVIEWS : "содержит"
    REVIEWS  ||--o| ANALYSIS_RESULTS : "имеет"

    PRODUCTS {
        int         id           PK
        text        name
        text        category
        timestamptz created_at
    }
    REVIEWS {
        bigint      id           PK
        int         product_id   FK
        text        text
        int         rating
        text        source
        timestamptz reviewed_at
        timestamptz created_at
        boolean     processed
    }
    ANALYSIS_RESULTS {
        bigint      id           PK
        bigint      review_id    FK
        text        sentiment
        real        confidence
        jsonb       topics
        timestamptz created_at
    }
```

## Диаграмма последовательности — создание отзыва

```mermaid
sequenceDiagram
    actor U as Пользователь
    participant API as FastAPI (backend)
    participant DB as PostgreSQL
    participant W as Worker

    U->>API: POST /api/reviews
    API->>DB: SELECT product
    API->>DB: INSERT review
    API->>DB: pg_notify('review_created', id)
    API-->>U: 201 Created (review)
    DB-->>W: NOTIFY review_created
    W->>DB: SELECT review
    W->>W: sentiment.classify(text)
    W->>DB: INSERT analysis_result
    W->>DB: UPDATE review SET processed=true
```

> **Реализовано** (Lab 4): `backend` публикует `pg_notify('review_created', <id>)` после INSERT отзыва. `worker` через `asyncpg` слушает канал `review_created`, при событии классифицирует тональность и сохраняет результат в `analysis_results`.

## Схема развёртывания

```mermaid
flowchart LR
    User[Пользователь / браузер] -->|HTTP :8000| API[backend<br/>FastAPI]
    User -->|HTTP :8001| ABAC[abac-service<br/>FastAPI]

    API -->|asyncpg| PG[(PostgreSQL :5432)]
    ABAC -->|asyncpg| PG
    W[worker] -->|LISTEN review_created| PG
    PG -->|NOTIFY review_created| W

    FW[flyway<br/>миграции] -->|V1, V2| PG

    subgraph Docker[Docker network: review-insight_default]
        API
        ABAC
        W
        PG
        FW
    end
```

## Структура репозитория

```
review-insight/
├── backend/            # FastAPI-приложение
│   └── app/
│       ├── main.py
│       ├── config.py
│       ├── db.py
│       ├── models.py
│       ├── schemas.py
│       ├── events.py   # (Lab 4)
│       ├── secrets.py  # (Lab 6)
│       └── api/
├── worker/             # PG LISTEN/NOTIFY consumer (Lab 4)
├── abac-service/       # ABAC-сервис (Lab 7)
├── migrations/         # Flyway V1, V2, ...
├── docs/               # эта документация
└── docker-compose.yml
```

## Ссылки

- [Развёртывание](deployment.md)
- [Руководство пользователя](user-guide.md)
