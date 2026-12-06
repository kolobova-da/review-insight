# Развёртывание

## Требования

- **Docker Desktop** 24+ (Windows/macOS) или **Docker Engine** 24+ (Linux)
- **Docker Compose** v2
- Свободные порты: **5432**, **8000**, **8001**

## Быстрый старт

### 1. Клонировать репозиторий

```bash
git clone <URL-репозитория> review-insight
cd review-insight
```

### 2. Подготовить `.env`

```bash
cp .env.example .env
```

> На Windows PowerShell: `Copy-Item .env.example .env`

### 3. Запустить

```bash
docker compose up -d --build
```

Первый запуск занимает **2–5 минут** (скачивание образов + сборка). Последующие — секунды.

### 4. Проверить

```bash
curl.exe http://localhost:8000/health
# {"status":"ok","service":"backend"}

curl.exe http://localhost:8001/health
# {"status":"ok","service":"abac"}
```

Swagger-документация: http://localhost:8000/docs

## Схема запуска

```mermaid
flowchart TD
    A[docker compose up -d --build] --> B[postgres<br/>запускается]
    B --> C{healthcheck<br/>pg_isready}
    C -->|OK| D[flyway<br/>migrate]
    D -->|V1, V2 applied| E[backend<br/>worker<br/>abac-service]
    E --> F[Все сервисы Up]
    C -->|fail| X[Контейнер<br/>перезапускается]
    X --> C
```

## Управление

| Команда                          | Что делает                             |
| -------------------------------- | -------------------------------------- |
| `docker compose ps`              | Статус контейнеров                     |
| `docker compose logs <сервис>`   | Логи (backend, flyway, worker, ...)    |
| `docker compose logs -f backend` | Логи в реальном времени                |
| `docker compose restart backend` | Перезапустить backend                  |
| `docker compose down`            | Остановить всё (данные сохраняются)    |
| `docker compose down -v`         | Остановить всё **и удалить данные БД** |

## Миграции БД (Flyway)

Файлы миграций: `migrations/V*__*.sql`.

**Применить новые миграции** (после добавления `V3__*.sql`):

```bash
docker compose run --rm flyway migrate
```

**Проверить историю применённых миграций:**

```bash
docker compose exec postgres psql -U postgres -d reviews -c "SELECT * FROM flyway_schema_history;"
```

**Пересоздать БД с нуля:**

```bash
docker compose down -v
docker compose up -d postgres flyway
docker compose logs flyway | Select-String "Successfully applied"
```

## Решение проблем

| Симптом                                               | Причина                   | Решение                                                                  |
| ----------------------------------------------------- | ------------------------- | ------------------------------------------------------------------------ |
| `port is already allocated`                           | Порт 5432/8000/8001 занят | Остановить старый Postgres или изменить `ports` в `docker-compose.yml`   |
| `Cannot connect to Docker daemon`                     | Docker Desktop не запущен | Запустить Docker Desktop                                                 |
| `Internal Server Error ... /dockerDesktopLinuxEngine` | Зависание WSL-движка      | В админ-PowerShell: `wsl --shutdown`, затем перезапустить Docker Desktop |
| Flyway `Exited (1)`                                   | Ошибка в SQL-миграции     | `docker compose logs flyway` — там ошибка и номер строки                 |

## Секреты (Lab 6 — HashiCorp Vault)

Креды БД хранятся **в Vault**, а не в `.env`. Приложение читает их при старте.

### Как это устроено

- Сервис `vault` — HashiCorp Vault 1.16 в **dev-режиме** (порт 8200).
- Сервис `vault-init` — одноразовый контейнер, кладёт секрет `secret/review-insight` с полем `database_url`.
- `backend/app/secrets.py` — читает секрет через `hvac` и переопределяет `settings.database_url` **до** создания SQLAlchemy engine.
- В `.env` (и `.env.example`) хранятся **только** `VAULT_ADDR`, `VAULT_TOKEN`, `VAULT_SECRET_PATH`.

### Проверка

Посмотреть секрет в Vault:

```bash
docker compose exec vault vault kv get secret/review-insight
```

Проверить, что backend загрузил URL из Vault:

```bash
docker compose logs backend | Select-String "database_url загружен"
```

Изменить секрет (без перезапуска Vault):

```bash
docker compose exec vault vault kv put secret/review-insight database_url='postgresql+asyncpg://postgres:postgres@postgres:5432/reviews'
```

### Важно

**Dev-режим Vault** — только для локальной разработки и демонстрации. В production используется:
- `vault server` с TLS и файлом конфигурации;
- аутентификация через AppRole/Kubernetes;
- хранилище секретов в PostgreSQL/Consul с auto-unseal.

`dev-root-token` — публично известный токен dev-режима, **нельзя** использовать в production.