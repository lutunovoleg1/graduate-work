# Local Telegram RAG Research Stand

Этот проект оформлен как исследовательский стенд для Retrieval-Augmented Generation по Telegram-экспорту. Архитектура разделяет ingestion, retrieval и generation в отдельные этапы и позволяет оценивать качество поиска независимо от генерации.

## 📁 Проектная архитектура

```text
graduate-work/
├── .gitignore
├── app.py                 # Экспериментальный стенд: ingestion, retrieval, reranking, synthesis
├── config.py              # Загрузка конфигурации
├── config.yaml            # Репрезентация экспериментальных параметров
├── database.py            # Фабрика для vector store и embeddings
├── ingestion.py           # Message-aware ingestion и parent/child chunking
├── retrieval.py           # Лексический поиск, dense retrieval, fusion и reranker
├── README.md              # Руководство и пояснение архитектуры
└── venv/                  # Локальное виртуальное окружение (игнорируется git)
```

## 🔬 Исследовательская логика

Пайплайн состоит из следующих модулей:

1. `ingestion.py` — нормализация Telegram-сообщений в единый canonical schema с полями `channel_id`, `channel_name`, `message_id`, `date`, `author`, `reply_to_message_id`, `forwarded_from`, `entities`, `media_type`, `raw_text`, `normalized_text`, `parent_id`, `chunk_id`.
2. `database.py` — создание векторного индекса на основе выбранного backend (`faiss`, `chroma`, `pgvector`).
3. `retrieval.py` — гибридный поиск:
   * лексический поиск по нормализованному тексту и сущностям,
   * dense retrieval по эмбеддингам,
   * fusion layer для комбинирования результатов,
   * reranker для финального упорядочивания.
4. `app.py` — проверка retrieval-стратегий через отдельные этапы и результирующую генерацию.

---

## 🚀 Быстрый запуск

1. Установите зависимости:
```bash
pip install langchain langchain-community langchain-huggingface langchain-ollama langchain-chroma langchain-postgres faiss-cpu psycopg2-binary pyyaml
```

2. Запустите `ollama` и скачайте модель:
```bash
ollama pull qwen2.5:3b
```

3. Выполните стенд:
```bash
python app.py
```

---

