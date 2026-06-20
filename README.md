# Price Lists & Estimates

Fullstack для работы с прайс-листами поставщиков, каталогом товаров, проектами и сметами.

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
