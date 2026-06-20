# Price Lists & Estimates

Fullstack MVP для работы с прайс-листами поставщиков, каталогом товаров, проектами и сметами.

Стек:

- Backend: Django, Django REST Framework, PostgreSQL, Celery, Redis
- Frontend: React, TypeScript, Vite, Axios
- Excel import: openpyxl
- Matching: exact SKU, exact normalized name, fuzzy matching, mock/OpenAI-compatible AI provider

## Быстрый запуск через Docker

```bash
cp backend/.env.example backend/.env
docker compose up --build
```

После старта:

- Frontend: http://localhost:5173
- Backend API: http://localhost:8000/api/
- Swagger: http://localhost:8000/api/docs/
- Django admin: http://localhost:8000/admin/

Создание superuser:

```bash
docker compose exec backend python manage.py createsuperuser
```

## Локальный запуск backend без Docker

```bash
cd backend
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
python manage.py migrate
python manage.py runserver
```

Отдельно запустить Redis и Celery worker:

```bash
celery -A config worker -l info
```

## Локальный запуск frontend

```bash
cd frontend
npm install
npm run dev
```

## Основной сценарий проверки

1. Зарегистрироваться или войти.
2. Создать поставщика.
3. Создать товары каталога.
4. Открыть карточку поставщика.
5. Загрузить Excel-прайс.
6. Посмотреть превью.
7. Настроить соответствие колонок.
8. Запустить парсинг.
9. Создать проект.
10. Загрузить смету.
11. Настроить колонки и распарсить.
12. Открыть смету и запустить сопоставление.
13. Проверить confidence, статус и цветовую индикацию.
14. Подтвердить, изменить или отметить позицию как “без соответствия”.

## Excel mapping

Пример mapping для прайса:

```json
{
  "header_row": 1,
  "data_start_row": 2,
  "columns": {
    "supplier_sku": "A",
    "name": "B",
    "unit": "C",
    "price": "D"
  }
}
```

Пример mapping для сметы:

```json
{
  "header_row": 1,
  "data_start_row": 2,
  "columns": {
    "item_code": "A",
    "name": "B",
    "unit": "C",
    "quantity": "D",
    "material_price": "E",
    "installation_price": "F"
  }
}
```

## AI matching

По умолчанию используется mock provider. Он не требует ключей и выбирает кандидата через fuzzy similarity.

Для OpenAI-compatible API нужно задать в backend/.env:

```env
AI_PROVIDER=openai
AI_API_KEY=...
AI_MODEL=gpt-4o-mini
AI_BASE_URL=https://api.openai.com/v1
```

Даже при ошибке AI система не падает: позиция получает статус `needs_review` или остается с fuzzy-кандидатом.

## Архитектура backend

- `users` — регистрация, JWT, текущий пользователь
- `suppliers` — поставщики, прайс-листы, строки прайсов
- `catalog` — внутренний каталог товаров
- `projects` — проекты
- `estimates` — сметы и позиции смет
- `imports_app` — preview Excel, mapping, парсинг значений
- `matching` — exact/fuzzy/AI сопоставление
- `common` — утилиты, base model

## Ограничения MVP

- Основная поддержка Excel: `.xlsx`.
- `.xls` отклоняется на уровне валидации, потому что `openpyxl` его не читает.
- WebSocket не используется, прогресс читается polling-запросами.
- Роли упрощены: есть JWT-авторизация, поле role у пользователя не реализовано отдельной permission-системой.
- AI provider подключаемый, но безопасный default — mock.
