# Local Telegram RAG Research Stand

Этот проект оформлен как исследовательский стенд для Retrieval-Augmented Generation по Telegram-экспорту. Архитектура разделяет ingestion, retrieval и generation в отдельные этапы и позволяет оценивать качество поиска независимо от генерации.

## 📁 Проектная архитектура

```text
graduate-work/
├── .env.example               # Шаблон переменных окружения для Docker
├── .gitignore
├── config.yaml                # Параметры пайплайна: модели, хранилище, чанкинг
├── config.py                  # Загрузка config.yaml + secrets.yaml
├── secrets.yaml               # Секреты (не коммитится) — API-ключи, пароли БД
│
├── ingestion.py               # Нормализация Telegram-сообщений, parent/child chunking
├── database.py                # Фабрика embedding-моделей и векторных хранилищ
├── retrieval.py               # LexicalIndex (BM25), DenseRetriever, HybridRetriever (RRF)
├── turbovec.py                # TurboVec — numpy brute-force cosine store (учебный baseline)
├── app.py                     # CLI-стенд: ingestion → retrieval → LLM-генерация
│
├── mock_posts.py              # Синтетический корпус Telegram-постов для тестов
├── benchmark.py               # Основной бенчмарк: 9 моделей × 5 хранилищ × 3 метода
├── benchmark_scale.py         # Scalability: latency и память при 83–3 000 чанках
├── benchmark_llm.py           # LLM-бенчмарк: latency, tok/s, faithfulness
├── benchmark_results.md       # Результаты всех прогонов и итоговые выводы
│
├── Dockerfile                 # Образ приложения
├── docker-compose.yml         # PostgreSQL+pgvector, Qdrant, PgAdmin, 5 вариантов app
├── init-db.sql                # CREATE EXTENSION vector для pgvector
└── requirements.txt           # Python-зависимости
```

## 🔬 Исследовательская логика

Пайплайн состоит из следующих модулей:

1. `ingestion.py` — нормализация Telegram-сообщений в единый canonical schema с полями `channel_id`, `channel_name`, `message_id`, `date`, `author`, `reply_to_message_id`, `forwarded_from`, `entities`, `media_type`, `raw_text`, `normalized_text`, `parent_id`, `chunk_id`.
2. `database.py` — создание векторного индекса на основе выбранного backend (`faiss`, `chroma`, `pgvector`, `qdrant`, `turbovec`).
3. `retrieval.py` — гибридный поиск:
   * лексический поиск по нормализованному тексту и сущностям,
   * dense retrieval по эмбеддингам,
   * fusion layer для комбинирования результатов,
   * reranker для финального упорядочивания.
4. `app.py` — проверка retrieval-стратегий через отдельные этапы и результирующую генерацию.

---

## 🚀 Быстрый запуск

1. Создайте виртуальное окружение и активируйте его, затем установите зависимости:
```bash
pip install -r requirements.txt
```

2. Запустите `ollama` и скачайте модель:
```bash
ollama pull qwen2.5:3b
```

3. Выполните стенд:
```bash
python app.py
```

### Работа с реальным Telegram-каналом
Для загрузки сообщений из Telegram-канала используйте `Telethon` и CLI-аргумент `--source channel`.

#### Получение Telegram API-ключей

1. Перейдите на https://my.telegram.org/apps
2. Авторизуйтесь с помощью номера телефона
3. Создайте новое приложение (потребуется название приложения)
4. Скопируйте `api_id` и `api_hash`
5. Добавьте их в `secrets.yaml`:

```yaml
telegram:
  api_id: YOUR_API_ID
  api_hash: YOUR_API_HASH
```

#### Запуск приложения полностью в Docker

```bash
docker-compose up --build -d
```

Если хотите запустить только приложение после того как базы уже подняты:

```bash
docker-compose up --build -d app
```

Для тестирования нескольких backend:

```bash
docker-compose up -d postgres qdrant
```

Запустить приложение с отдельным контейнером для каждого backend:

```bash
docker-compose up --build -d app-faiss
``` 

```bash
docker-compose up --build -d app-chroma
``` 

```bash
docker-compose up --build -d app-qdrant
``` 

```bash
docker-compose up --build -d app-turbovec
```

Если нужно выполнить только одну тестовую проверку внутри контейнера:

```bash
docker-compose exec app-qdrant python app.py --vector-store qdrant
```

или

```bash
docker-compose exec app-faiss python app.py --vector-store faiss
```

### Векторные хранилища
Проект поддерживает несколько backend для векторного поиска. В `config.yaml` задаётся `vector_store.type`.

| Backend | Тип | Где запускается | Особенности |
|---|---|---|---|
| `faiss` | In-memory | Приложение | Быстрый для небольших наборов, не требует внешних сервисов |
| `chroma` | Локальный диск | Приложение | Удобно для экспериментов, поддерживает persist_directory |
| `pgvector` | PostgreSQL + pgvector | Docker `postgres` | Стабильное хранение, фильтрация по metadata, SQL-интерфейс |
| `qdrant` | Векторная СУБД | Docker `qdrant` | Внешний векторный сервис, подходит для сравнения с настоящим поиском |
| `turbovec` | Локальный индекс | Приложение | Экспериментальная компрессия, низкая память |

#### Запуск бэкендов в Docker

Чтобы поднять все сервисы для тестов:

```bash
docker-compose up -d postgres qdrant
```

Запустите приложение для конкретного backend:

```bash
docker-compose up --build -d app-faiss
```

```bash
docker-compose up --build -d app-chroma
```

```bash
docker-compose up --build -d app-qdrant
```

```bash
docker-compose up --build -d app-turbovec
```

Если хотите выполнить одну проверку внутри контейнера:

```bash
docker-compose exec app-qdrant python app.py --vector-store qdrant
```

или

```bash
docker-compose exec app-faiss python app.py --vector-store faiss
```

### Публичная страница t.me
Если канал публичный, можно загружать посты напрямую с `t.me/s/<channel>` без `api_id` и `api_hash`.

```bash
python app.py --source tme --channel moving_to_ds --limit 200
```

### Локальный экспорт Telegram Desktop
Если вы экспортировали канал в JSON, можно загрузить данные из файла напрямую.

```bash
python app.py --source export --file exports/moving_to_ds.json
```

Формат должен быть `Машиночитаемый JSON`.

---

## 🐳 Docker для PostgreSQL

Проект включает `docker-compose.yml` для запуска PostgreSQL с поддержкой pgvector и PgAdmin.

### Быстрый запуск PostgreSQL в Docker

```bash
docker-compose up -d postgres
```

Это запустит:
- **PostgreSQL 16 с pgvector** на `localhost:5432`
- **PgAdmin** на `http://localhost:5050` (admin@example.com / admin)
- **pgvector extension** и индексы для быстрого поиска

Обновите `secrets.yaml`:
```yaml
vector_store:
  postgres:
    host: "localhost"
    password: "mysecretpassword"
```

### Запуск всего стека в Docker

```bash
docker-compose up --build
```

Это запустит PostgreSQL + приложение вместе. Приложение использует `--source mock` по умолчанию.

### Параметры переменных окружения

```bash
POSTGRES_PASSWORD=your_password docker-compose up -d postgres
```

---

## 📊 Результаты бенчмарков

Подробные результаты экспериментов — в файле [benchmark_results.md](benchmark_results.md):

- Сравнение 9 embedding-моделей (Recall@5, MRR, latency)
- 5 векторных хранилищ: качество, latency, память, масштабируемость (83–3 000 чанков)
- Сравнение LLM: qwen2.5:3b vs llama3.2:3b vs gemma3:1b
- Итоговые рекомендации по стеку для Telegram RAG-бота

