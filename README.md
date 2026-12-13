# agima-ai-api

Каркас AI-сервиса: FastAPI + универсальный LLM-клиент с fallback по бесплатным
моделям OpenRouter / OrcaRouter.

## Стек
Python 3.12+, FastAPI, Pydantic v2, openai (AsyncOpenAI), httpx, pytest.

## Быстрый старт (Windows)
```powershell
python -m venv .venv
.\.venv\Scripts\activate
pip install -r requirements.txt -r requirements-dev.txt
copy .env.example .env   # впиши OPENROUTER_API_KEY
uvicorn app.main:create_app --factory --reload --port 8000
```
Swagger: http://127.0.0.1:8000/docs
Без ключа сервис стартует: `/health` → ok, `/api/analyze` → 503.

## Эндпоинты
- `GET /health` — статус + доступность LLM и список роутеров
- `POST /api/analyze` `{"text": "..."}` → `{"summary", "keywords", "model"}` —
  structured JSON от LLM с валидацией ответа Pydantic

## Тесты
```powershell
pytest          # unit: моки, без сети
pytest -m llm   # smoke: реальный запрос (нужен ключ в .env)
```

## Почему OpenRouter и бесплатные модели
- Доступно из Беларуси без иностранных карт: free-модели, оплата не требуется.
- Два роутера: OpenRouter основной, OrcaRouter fallback. Плоская очередь:
  при RateLimit / Timeout / 404 / невалидном JSON — мгновенное переключение
  модели/роутера, без ожидания и retry-пауз (учёт rate-лимитов).
- Автоподбор актуальных free-моделей через `/models` (суффиксы `:free`/`-free`
  или pricing=0), кэш на 7 дней, приоритет по ключевым словам.
- Сверка fallback-списка моделей: `python -m scripts.check_models`.

## Структура
- `core/` — config (pydantic-settings), логи (run-директория + JSONL-трейс),
  model_resolver, openrouter_utils, llm_client, agnes (опциональный CLI-агент)
- `app/` — FastAPI app factory, routes, schemas
- `tests/` — unit + smoke (`@pytest.mark.llm`)
- `scripts/` — сверка free-моделей с живым API

## Ограничения
- `KNOWN_FREE_MODELS` — резервный список, ID быстро устаревают; основной
  путь — живой `/models`.
- Секреты только в `.env` (в git — `.env.example`).
