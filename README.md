# Local Telegram RAG Research Stand

Этот проект оформлен как исследовательский стенд для Retrieval-Augmented Generation по Telegram-экспорту. В отличие от простых demo-решений, архитектура разделяет ingestion, retrieval и generation в отдельные этапы и позволяет оценивать качество поиска отдельно от конечной генерации.

## 📁 Проектная архитектура

```text
graduate-work/
├── .gitignore
├── AGENTS.md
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

Пайплайн теперь состоит из следующих обязательных модулей:

1. `ingestion.py` — нормализация Telegram-сообщений в единый canonical schema с полями `channel_id`, `channel_name`, `message_id`, `date`, `author`, `reply_to_message_id`, `forwarded_from`, `entities`, `media_type`, `raw_text`, `normalized_text`, `parent_id`, `chunk_id`.
2. `database.py` — создание векторного индекса на основе выбранного backend (`faiss`, `chroma`, `pgvector`).
3. `retrieval.py` — гибридный поиск:
   * лексический поиск по нормализованному тексту и сущностям,
   * dense retrieval по эмбеддингам,
   * fusion layer для комбинирования результатов,
   * reranker для финального упорядочивания.
4. `app.py` — отдельная оценка retrieval-стратегий, а не «один happy path».

---

## 🧩 Что изменено

* `app.py` больше не использует прямой `RecursiveCharacterTextSplitter` на сырых Telegram-постах.
* В качестве базовой единицы используется одно сообщение/пост, а не произвольный символьный чанк.
* Длинные сообщения дробятся только после canonical ingestion и получают `parent_id`.
* Retrieval теперь разбит на `lexical`, `dense`, `hybrid`, `reranking`.
* Генерация ответа ориентирована на доказательность: модель получает контекст и должна ссылаться на `message_id`, `date`, `channel`.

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

## 📌 Рекомендации для ВКР

* Докажите, что retrieval оценивается отдельно: сравните результаты lexical vs dense vs hybrid.
* Используйте `metadata_filter` для контроля поиска по каналу, автору и дате.
* Покажите, что reranking меняет порядок кандидатов и улучшает groundedness.
* В ответе фиксируйте `message_id`, `date`, `channel`, чтобы оценить faithfulness.
