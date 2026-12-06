# Руководство пользователя

## Что умеет система

- Создавать продукты (с названием и категорией)
- Принимать отзывы клиентов по продуктам (текст, оценка 1–5, источник)
- В фоновом режиме размечать отзывы по тональности (positive / neutral / negative) — *функционал появится в Лабораторной №4*

## Доступ

- **Swagger UI** (интерактивно): http://localhost:8000/docs
- **ABAC-сервис**: http://localhost:8001/docs (Лабораторная №7)
- Прямые HTTP-запросы через curl / Postman / Python

## Работа с продуктами

### Создать продукт

```bash
curl -X POST http://localhost:8000/api/products \
  -H "Content-Type: application/json" \
  -d '{"name": "Смартфон X", "category": "electronics"}'
```

Ответ:

```json
{
  "id": 1,
  "name": "Смартфон X",
  "category": "electronics",
  "created_at": "2026-12-06T02:05:21.297950Z"
}
```

> **Windows PowerShell:** используйте `Invoke-RestMethod` (см. ниже) — `curl.exe` в PowerShell ломает кириллицу.

```powershell
$body = @{ name = "Смартфон X"; category = "electronics" } | ConvertTo-Json
$bytes = [System.Text.Encoding]::UTF8.GetBytes($body)
Invoke-RestMethod -Uri http://localhost:8000/api/products -Method Post -Body $bytes -ContentType "application/json; charset=utf-8"
```

### Список продуктов

```bash
curl http://localhost:8000/api/products
```

## Работа с отзывами

### Создать отзыв

```bash
curl -X POST http://localhost:8000/api/reviews \
  -H "Content-Type: application/json" \
  -d '{"product_id": 1, "text": "Отличный товар, рекомендую", "rating": 5}'
```

Обязательные поля:

| Поле | Тип | Ограничения |
|---|---|---|
| `product_id` | int | должен существовать |
| `text` | string | 1–10 000 символов |
| `rating` | int | 1–5, опционально |
| `source` | string | опционально (например, «site», «app») |
| `reviewed_at` | datetime | опционально |

### Список отзывов

```bash
curl http://localhost:8000/api/reviews
```

Параметр `limit` (по умолчанию 50): `?limit=100`.

### Один отзыв

```bash
curl http://localhost:8000/api/reviews/1
```

## Классы тональности

| Класс | Значение | Confidence |
|---|---|---|
| `positive` | Позитивный отзыв | 0.0–1.0 |
| `neutral` | Нейтральный | 0.0–1.0 |
| `negative` | Негативный | 0.0–1.0 |

> **Текущая версия:** поле `analysis` в ответе всегда `null` — воркер ещё не размечает. Появится в Лабораторной №4.

## Примеры ошибок

| HTTP-код | Когда |
|---|---|
| **400** | `product_id` не существует / невалидные поля |
| **404** | Отзыв с таким `id` не найден |
| **409** | Продукт с таким именем уже есть |
| **422** | Не пройдена валидация Pydantic (например, `rating=10`) |