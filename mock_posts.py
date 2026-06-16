MOCK_POSTS = [
    {
        "channel_id": "1001", "channel_name": "telegram-research", "message_id": "5001",
        "date": "2026-06-01", "author": "admin", "reply_to_message_id": None, "forwarded_from": None, "media_type": None,
        "text": "Сегодня настроили Ollama локально на процессоре Intel i5. Использовали модель Qwen2.5-3B. Ответы генерируются со скоростью 12 токенов в секунду, оперативки съело около 2.5 гигабайт. Русский язык понимает отлично.",
    },
    {
        "channel_id": "1001", "channel_name": "telegram-research", "message_id": "5002",
        "date": "2026-06-03", "author": "researcher", "reply_to_message_id": "5001", "forwarded_from": None, "media_type": None,
        "text": "Важное напоминание про RAG-системы. Для коротких постов из мессенджеров размер чанка (chunk_size) лучше ставить небольшим — около 300-500 символов, иначе в один вектор замешается слишком много разных мыслей.",
    },
    {
        "channel_id": "1002", "channel_name": "ml-notes", "message_id": "6001",
        "date": "2026-06-04", "author": "analyst", "reply_to_message_id": None, "forwarded_from": None, "media_type": None,
        "text": "Сравниваем векторные базы данных. FAISS идеален для тестов «в памяти» на ноутбуке. Chroma хороша для простых локальных скриптов. Если нужен продакшн с мета-фильтрами, лучше сразу разворачивать pgvector в Docker.",
    },
    {
        "channel_id": "1002", "channel_name": "ml-notes", "message_id": "6002",
        "date": "2026-06-05", "author": "analyst", "reply_to_message_id": None, "forwarded_from": None, "media_type": None,
        "text": "Попробовали bge-m3 через Ollama как embedding-модель. Качество retrieval на русском заметно лучше, чем у all-MiniLM — правильно находит семантически близкие фрагменты даже без точного совпадения слов.",
    },
    {
        "channel_id": "1001", "channel_name": "telegram-research", "message_id": "5003",
        "date": "2026-06-06", "author": "admin", "reply_to_message_id": None, "forwarded_from": None, "media_type": None,
        "text": "Тест hybrid retrieval: лексический поиск хорошо ловит точные термины (pgvector, chunk_size), dense — семантические запросы. Fusion по RRF даёт стабильно лучший top-5, чем каждый метод по отдельности.",
    },
    # --- синтетические посты ---
    {
        "channel_id": "1001", "channel_name": "telegram-research", "message_id": "5004",
        "date": "2026-06-07", "author": "admin", "reply_to_message_id": None, "forwarded_from": None, "media_type": None,
        "text": "Протестировали parent-child chunking: большие документы делим на parent-чанки по 1000 символов, каждый индексируем child-фрагментами по 200. При поиске возвращаем parent. Контекст в ответе стал значительно богаче.",
    },
    {
        "channel_id": "1002", "channel_name": "ml-notes", "message_id": "6003",
        "date": "2026-06-07", "author": "analyst", "reply_to_message_id": None, "forwarded_from": None, "media_type": None,
        "text": "Qdrant vs pgvector: Qdrant быстрее на ANN-поиске (HNSW), pgvector проще интегрировать если уже используете PostgreSQL. Для Telegram-архива с фильтрацией по дате и каналу pgvector удобнее из-за SQL.",
    },
    {
        "channel_id": "1001", "channel_name": "telegram-research", "message_id": "5005",
        "date": "2026-06-08", "author": "researcher", "reply_to_message_id": None, "forwarded_from": None, "media_type": None,
        "text": "Reranker на базе LLM переранжировал top-10 кандидатов и поставил первым документ, который dense retrieval выдал только на 7-й позиции. Разница в faithfulness ответа ощутимая.",
    },
    {
        "channel_id": "1002", "channel_name": "ml-notes", "message_id": "6004",
        "date": "2026-06-08", "author": "analyst", "reply_to_message_id": None, "forwarded_from": None, "media_type": None,
        "text": "LangChain vs LlamaIndex для RAG: LangChain гибче в кастомизации цепочек, LlamaIndex из коробки лучше для document retrieval с иерархическими индексами. Для исследовательского стенда выбрали LangChain.",
    },
    {
        "channel_id": "1001", "channel_name": "telegram-research", "message_id": "5006",
        "date": "2026-06-09", "author": "admin", "reply_to_message_id": None, "forwarded_from": None, "media_type": None,
        "text": "Метрики для оценки retrieval: Recall@K показывает долю релевантных документов в топ-K, MRR — позицию первого правильного ответа. Для нашего стенда ориентируемся на Recall@5 и MRR.",
    },
    {
        "channel_id": "1002", "channel_name": "ml-notes", "message_id": "6005",
        "date": "2026-06-09", "author": "analyst", "reply_to_message_id": None, "forwarded_from": None, "media_type": None,
        "text": "Ollama поддерживает параллельные запросы через --parallel флаг. На 8 GB RAM можно держать одновременно embedding-модель (bge-m3) и генеративную (qwen2.5:3b) без выгрузки весов.",
    },
    {
        "channel_id": "1001", "channel_name": "telegram-research", "message_id": "5007",
        "date": "2026-06-10", "author": "researcher", "reply_to_message_id": "5006", "forwarded_from": None, "media_type": None,
        "text": "Добавили metadata_filter по каналу и автору. Теперь можно искать только в ml-notes или только по постам конкретного автора. Фильтрация работает до retrieval, что ускоряет поиск.",
    },
    {
        "channel_id": "1002", "channel_name": "ml-notes", "message_id": "6006",
        "date": "2026-06-10", "author": "analyst", "reply_to_message_id": None, "forwarded_from": None, "media_type": None,
        "text": "sentence-transformers/paraphrase-multilingual-mpnet-base-v2 против bge-m3: второй выигрывает по MTEB Retrieval на русском языке, но требует больше RAM. Для продакшна берём bge-m3.",
    },
    {
        "channel_id": "1001", "channel_name": "telegram-research", "message_id": "5008",
        "date": "2026-06-11", "author": "admin", "reply_to_message_id": None, "forwarded_from": None, "media_type": None,
        "text": "Экспорт Telegram Desktop в формате JSON содержит все поля: id, date, from, text, reply_to_message_id, forwarded_from. Парсинг через ingest_telegram_export занимает секунды на 10 000 сообщений.",
    },
    {
        "channel_id": "1002", "channel_name": "ml-notes", "message_id": "6007",
        "date": "2026-06-11", "author": "analyst", "reply_to_message_id": None, "forwarded_from": None, "media_type": None,
        "text": "HNSW индекс в pgvector: установите ef_construction=200 и m=16 для баланса между скоростью поиска и точностью. При ef_search=100 recall практически не отличается от точного поиска на наших данных.",
    },
    {
        "channel_id": "1001", "channel_name": "telegram-research", "message_id": "5009",
        "date": "2026-06-12", "author": "researcher", "reply_to_message_id": None, "forwarded_from": None, "media_type": None,
        "text": "Попробовали TurboVec как альтернативу FAISS с квантизацией векторов. Размер индекса уменьшился в 4 раза, скорость поиска выросла, но Recall@10 упал с 0.94 до 0.87. Компромисс принятый для IoT-устройств.",
    },
    {
        "channel_id": "1002", "channel_name": "ml-notes", "message_id": "6008",
        "date": "2026-06-12", "author": "analyst", "reply_to_message_id": None, "forwarded_from": None, "media_type": None,
        "text": "Нормализация текста Telegram-сообщений: убираем @упоминания, #хештеги оставляем как есть (они несут смысл), emoji конвертируем в текстовое описание через emoji-lib. Качество эмбеддингов заметно улучшилось.",
    },
    {
        "channel_id": "1001", "channel_name": "telegram-research", "message_id": "5010",
        "date": "2026-06-13", "author": "admin", "reply_to_message_id": None, "forwarded_from": None, "media_type": None,
        "text": "Latency benchmark: FAISS in-memory — 3ms, Chroma локально — 15ms, pgvector с HNSW — 8ms, Qdrant — 5ms. Для интерактивного поиска все варианты достаточно быстрые, разница ощущается только при batch-запросах.",
    },
    {
        "channel_id": "1002", "channel_name": "ml-notes", "message_id": "6009",
        "date": "2026-06-13", "author": "analyst", "reply_to_message_id": None, "forwarded_from": None, "media_type": None,
        "text": "Qwen2.5:7b на CPU генерирует ~4 токена/сек. Для исследовательского стенда достаточно, для продакшна с несколькими пользователями нужна GPU или квантизация до Q4_K_M.",
    },
    {
        "channel_id": "1001", "channel_name": "telegram-research", "message_id": "5011",
        "date": "2026-06-14", "author": "researcher", "reply_to_message_id": None, "forwarded_from": None, "media_type": None,
        "text": "Добавили streaming генерации: первый токен появляется через 200-400ms, пользователь видит ответ постепенно. UX значительно лучше, чем ждать полного ответа 10-20 секунд.",
    },
    {
        "channel_id": "1002", "channel_name": "ml-notes", "message_id": "6010",
        "date": "2026-06-14", "author": "analyst", "reply_to_message_id": None, "forwarded_from": None, "media_type": None,
        "text": "Cosine similarity vs L2 distance для эмбеддингов: для нормализованных векторов (как у bge-m3) результаты одинаковые. FAISS по умолчанию использует L2, для cosine нужен IndexFlatIP с нормализованными векторами.",
    },
    {
        "channel_id": "1001", "channel_name": "telegram-research", "message_id": "5012",
        "date": "2026-06-15", "author": "admin", "reply_to_message_id": None, "forwarded_from": None, "media_type": None,
        "text": "Проблема галлюцинаций в RAG: модель иногда добавляет факты которых нет в контексте. Решение — явно прописать в системном промпте «отвечай только на основе предоставленных фрагментов» и проверять message_id в ответе.",
    },
    {
        "channel_id": "1002", "channel_name": "ml-notes", "message_id": "6011",
        "date": "2026-06-15", "author": "analyst", "reply_to_message_id": None, "forwarded_from": None, "media_type": None,
        "text": "Протестировали retrieval на 5000 сообщениях из реального канала. FAISS держит весь индекс в ~150MB RAM. Скорость индексации: 5000 документов через bge-m3 — около 3 минут на CPU.",
    },
    {
        "channel_id": "1001", "channel_name": "telegram-research", "message_id": "5013",
        "date": "2026-06-16", "author": "researcher", "reply_to_message_id": None, "forwarded_from": None, "media_type": None,
        "text": "Reciprocal Rank Fusion (RRF) для гибридного поиска: score = sum(1 / (k + rank_i)) по всем retrieval-методам. При k=60 хорошо балансирует между lexical и dense без тонкой настройки весов.",
    },
    {
        "channel_id": "1002", "channel_name": "ml-notes", "message_id": "6012",
        "date": "2026-06-16", "author": "analyst", "reply_to_message_id": None, "forwarded_from": None, "media_type": None,
        "text": "Docker Compose для стенда: postgres с pgvector и qdrant поднимаются за 20 секунд. Volume монтируем для persistence данных между перезапусками. Без Docker каждый запуск переиндексирует с нуля.",
    },
    {
        "channel_id": "1001", "channel_name": "telegram-research", "message_id": "5014",
        "date": "2026-06-17", "author": "admin", "reply_to_message_id": None, "forwarded_from": None, "media_type": None,
        "text": "Telethon для загрузки канала через MTProto API: нужен api_id и api_hash с my.telegram.org. Первый запуск требует авторизации по SMS. Сессия сохраняется в .session файл для повторных запусков.",
    },
    {
        "channel_id": "1002", "channel_name": "ml-notes", "message_id": "6013",
        "date": "2026-06-17", "author": "analyst", "reply_to_message_id": None, "forwarded_from": None, "media_type": None,
        "text": "Faithfulness vs Relevance в RAG оценке: faithfulness — ответ соответствует контексту, relevance — контекст соответствует вопросу. Можно провалить retrieval (низкий relevance) но написать правдивый ответ по плохому контексту.",
    },
    {
        "channel_id": "1001", "channel_name": "telegram-research", "message_id": "5015",
        "date": "2026-06-18", "author": "researcher", "reply_to_message_id": None, "forwarded_from": None, "media_type": None,
        "text": "Чанкинг по предложениям vs по токенам: для Telegram-постов лучше по предложениям — посты короткие и каждое предложение несёт отдельную мысль. Chunk overlap в 20% помогает не терять контекст на границах.",
    },
    {
        "channel_id": "1002", "channel_name": "ml-notes", "message_id": "6014",
        "date": "2026-06-18", "author": "analyst", "reply_to_message_id": None, "forwarded_from": None, "media_type": None,
        "text": "pgvector extension для PostgreSQL: установка через CREATE EXTENSION vector; Индекс типа ivfflat быстрее для больших коллекций (>100k), hnsw точнее для средних. Для Telegram-архива до 50k постов — hnsw.",
    },
    {
        "channel_id": "1001", "channel_name": "telegram-research", "message_id": "5016",
        "date": "2026-06-19", "author": "admin", "reply_to_message_id": None, "forwarded_from": None, "media_type": None,
        "text": "Публичные каналы Telegram доступны через t.me/s/channel без API ключей. Парсинг через BeautifulSoup: класс .tgme_widget_message_text содержит текст. Лимит — около 20 постов за запрос.",
    },
    {
        "channel_id": "1002", "channel_name": "ml-notes", "message_id": "6015",
        "date": "2026-06-19", "author": "analyst", "reply_to_message_id": None, "forwarded_from": None, "media_type": None,
        "text": "Nomic-embed-text-v2-moe — новая многоязычная MoE модель для эмбеддингов. Меньше весов активируется per-token, быстрее на CPU. Сравниваем с bge-m3 на русских текстах в следующем тесте.",
    },
    {
        "channel_id": "1001", "channel_name": "telegram-research", "message_id": "5017",
        "date": "2026-06-20", "author": "researcher", "reply_to_message_id": None, "forwarded_from": None, "media_type": None,
        "text": "Добавили фильтрацию по дате в retrieval: date_from и date_to в конфиге ограничивают поиск по временному периоду. Полезно для поиска только свежих постов или анализа конкретного промежутка.",
    },
    {
        "channel_id": "1002", "channel_name": "ml-notes", "message_id": "6016",
        "date": "2026-06-20", "author": "analyst", "reply_to_message_id": None, "forwarded_from": None, "media_type": None,
        "text": "Llama3.2:3b на русском хуже Qwen2.5:3b — путается в падежах, иногда отвечает по-английски. Для русскоязычного архива Qwen предпочтительнее. Mistral:7b хорош но требует 5GB RAM.",
    },
    {
        "channel_id": "1001", "channel_name": "telegram-research", "message_id": "5018",
        "date": "2026-06-21", "author": "admin", "reply_to_message_id": None, "forwarded_from": None, "media_type": None,
        "text": "Форматирование сообщений: медиафайлы (фото, видео) в Telegram приходят отдельно от текста. В нашем пайплайне media_type фиксируем в метаданных, но сам файл не обрабатываем — только текстовый caption.",
    },
    {
        "channel_id": "1002", "channel_name": "ml-notes", "message_id": "6017",
        "date": "2026-06-21", "author": "analyst", "reply_to_message_id": None, "forwarded_from": None, "media_type": None,
        "text": "Chroma persist_directory: данные сохраняются на диск автоматически. При следующем запуске можно загрузить уже существующую коллекцию без переиндексации. Удобно для инкрементального добавления новых постов.",
    },
    {
        "channel_id": "1001", "channel_name": "telegram-research", "message_id": "5019",
        "date": "2026-06-22", "author": "researcher", "reply_to_message_id": "5018", "forwarded_from": None, "media_type": None,
        "text": "Репостные сообщения (forwarded_from) несут контекст из другого канала. Включаем источник в метаданные, чтобы при генерации ответа модель могла указать оригинальный канал-источник.",
    },
    {
        "channel_id": "1002", "channel_name": "ml-notes", "message_id": "6018",
        "date": "2026-06-22", "author": "analyst", "reply_to_message_id": None, "forwarded_from": None, "media_type": None,
        "text": "Размерность эмбеддингов: bge-m3 — 1024, all-MiniLM — 384. Большая размерность точнее, но FAISS индекс занимает больше памяти (в 2.7 раза). На 10k документов разница ~30MB — незначительно.",
    },
    {
        "channel_id": "1001", "channel_name": "telegram-research", "message_id": "5020",
        "date": "2026-06-23", "author": "admin", "reply_to_message_id": None, "forwarded_from": None, "media_type": None,
        "text": "Оценка retrieval без разметки: используем LLM-as-a-judge — просим модель оценить релевантность найденных документов запросу по шкале 1-5. Быстро, но субъективно. Для дипломной работы достаточно.",
    },
    {
        "channel_id": "1002", "channel_name": "ml-notes", "message_id": "6019",
        "date": "2026-06-23", "author": "analyst", "reply_to_message_id": None, "forwarded_from": None, "media_type": None,
        "text": "В pgvector фильтрация по metadata работает через WHERE clause в SQL. Например: WHERE metadata->>'channel_name' = 'ml-notes'. Совмещение vector search и SQL-фильтров — главное преимущество над чистыми vector DB.",
    },
    {
        "channel_id": "1001", "channel_name": "telegram-research", "message_id": "5021",
        "date": "2026-06-24", "author": "researcher", "reply_to_message_id": None, "forwarded_from": None, "media_type": None,
        "text": "Добавили поле entities в метаданные: список упомянутых технологий, моделей и продуктов. Лексический поиск по entities даёт дополнительный буст для технических запросов типа 'что писали про FAISS'.",
    },
    {
        "channel_id": "1002", "channel_name": "ml-notes", "message_id": "6020",
        "date": "2026-06-24", "author": "analyst", "reply_to_message_id": None, "forwarded_from": None, "media_type": None,
        "text": "Batch embedding через Ollama: отправляем 32 текста за раз вместо по одному. Throughput вырастает в 8 раз при той же латентности. Для индексации больших архивов это критично.",
    },
    {
        "channel_id": "1001", "channel_name": "telegram-research", "message_id": "5022",
        "date": "2026-06-25", "author": "admin", "reply_to_message_id": None, "forwarded_from": None, "media_type": None,
        "text": "Нашли баг: при chunk_overlap=0 некоторые предложения на границах чанков теряются. Установили overlap=40 символов — перекрытие гарантирует непрерывность контекста на стыке фрагментов.",
    },
    {
        "channel_id": "1002", "channel_name": "ml-notes", "message_id": "6021",
        "date": "2026-06-25", "author": "analyst", "reply_to_message_id": None, "forwarded_from": None, "media_type": None,
        "text": "Sparse embeddings (BM25, SPLADE) vs dense: sparse точнее для редких терминов и точных названий, dense лучше ловит смысл. В нашем гибриде используем BM25 для lexical и bge-m3 для dense части.",
    },
    {
        "channel_id": "1001", "channel_name": "telegram-research", "message_id": "5023",
        "date": "2026-06-26", "author": "researcher", "reply_to_message_id": None, "forwarded_from": None, "media_type": None,
        "text": "Инкрементальное обновление индекса: новые посты добавляем через vector_store.add_documents() без полной переиндексации. В pgvector это транзакционная операция, в FAISS нужно пересобирать индекс.",
    },
    {
        "channel_id": "1002", "channel_name": "ml-notes", "message_id": "6022",
        "date": "2026-06-26", "author": "analyst", "reply_to_message_id": None, "forwarded_from": None, "media_type": None,
        "text": "Температура LLM при генерации: temperature=0.0 для фактических ответов по архиву, temperature=0.7 для творческих задач. В RAG-системах лучше держать ниже 0.2 — меньше отклонений от контекста.",
    },
    {
        "channel_id": "1001", "channel_name": "telegram-research", "message_id": "5024",
        "date": "2026-06-27", "author": "admin", "reply_to_message_id": None, "forwarded_from": None, "media_type": None,
        "text": "Попробовали Jina Reranker v2 вместо LLM-reranker. Специализированная модель для reranking работает быстрее (50ms vs 2s) и точнее упорядочивает кандидатов. Минус — дополнительные 500MB RAM.",
    },
    {
        "channel_id": "1002", "channel_name": "ml-notes", "message_id": "6023",
        "date": "2026-06-27", "author": "analyst", "reply_to_message_id": None, "forwarded_from": None, "media_type": None,
        "text": "Snowflake Arctic Embed 2 (568M) добавил поддержку мультиязычности. Сравнение с bge-m3 на наших тестах: Arctic немного хуже на русском (NDCG@10: 0.71 vs 0.76), но быстрее на 30%.",
    },
    {
        "channel_id": "1001", "channel_name": "telegram-research", "message_id": "5025",
        "date": "2026-06-28", "author": "researcher", "reply_to_message_id": None, "forwarded_from": None, "media_type": None,
        "text": "Ответы на треды в Telegram: reply_to_message_id связывает сообщения в цепочку. Строим parent-child граф для восстановления контекста разговора. Это критично для анализа дискуссий.",
    },
    {
        "channel_id": "1002", "channel_name": "ml-notes", "message_id": "6024",
        "date": "2026-06-28", "author": "analyst", "reply_to_message_id": None, "forwarded_from": None, "media_type": None,
        "text": "Мониторинг RAM при работе стенда: bge-m3 занимает ~600MB, FAISS индекс для 5k документов ~80MB, Qwen2.5:3b ~2.5GB. Итого на среднем ноутбуке с 8GB комфортно работает без свопа.",
    },
    {
        "channel_id": "1001", "channel_name": "telegram-research", "message_id": "5026",
        "date": "2026-06-29", "author": "admin", "reply_to_message_id": None, "forwarded_from": None, "media_type": None,
        "text": "Системный промпт влияет на качество ответа сильнее, чем выбор модели. Чёткие инструкции 'отвечай на русском', 'указывай message_id', 'не выдумывай' дают стабильно лучший результат.",
    },
    {
        "channel_id": "1002", "channel_name": "ml-notes", "message_id": "6025",
        "date": "2026-06-29", "author": "analyst", "reply_to_message_id": None, "forwarded_from": None, "media_type": None,
        "text": "Сравнение форматов экспорта Telegram: JSON содержит полную структуру с media, HTML — только текст с форматированием. Для RAG берём JSON — там есть все метаданные включая forwarded_from и reply_to.",
    },
    {
        "channel_id": "1001", "channel_name": "telegram-research", "message_id": "5027",
        "date": "2026-06-30", "author": "researcher", "reply_to_message_id": None, "forwarded_from": None, "media_type": None,
        "text": "Добавили логирование времени каждого этапа: ingestion, embedding, indexing, retrieval, reranking, generation. Самый долгий — embedding на CPU: 3 минуты для 5000 постов через bge-m3.",
    },
    {
        "channel_id": "1002", "channel_name": "ml-notes", "message_id": "6026",
        "date": "2026-06-30", "author": "analyst", "reply_to_message_id": None, "forwarded_from": None, "media_type": None,
        "text": "FAISS IndexIVFFlat против IndexFlatL2: FlatL2 — точный поиск O(n), IVFFlat — приближённый через кластеры. При 10k документов FlatL2 быстрее из-за накладных расходов IVF. Переключаемся при >100k.",
    },
    {
        "channel_id": "1001", "channel_name": "telegram-research", "message_id": "5028",
        "date": "2026-07-01", "author": "admin", "reply_to_message_id": None, "forwarded_from": None, "media_type": None,
        "text": "Context window у Qwen2.5:3b — 32768 токенов. При топ-5 чанках по 400 символов контекст занимает ~600 токенов. Хватает места для системного промпта и истории диалога. Проблем с длиной не возникло.",
    },
    {
        "channel_id": "1002", "channel_name": "ml-notes", "message_id": "6027",
        "date": "2026-07-01", "author": "analyst", "reply_to_message_id": None, "forwarded_from": None, "media_type": None,
        "text": "Добавили дедупликацию при ingestion: хэш текста сообщения проверяется перед добавлением в индекс. Репосты одного контента в разных каналах не засоряют базу дублями.",
    },
    {
        "channel_id": "1001", "channel_name": "telegram-research", "message_id": "5029",
        "date": "2026-07-02", "author": "researcher", "reply_to_message_id": None, "forwarded_from": None, "media_type": None,
        "text": "Ollama REST API: POST /api/embeddings принимает {model, prompt}, возвращает вектор. Можно интегрировать напрямую без LangChain если нужна минимальная зависимость. Для стенда используем OllamaEmbeddings из langchain-ollama.",
    },
    {
        "channel_id": "1002", "channel_name": "ml-notes", "message_id": "6028",
        "date": "2026-07-02", "author": "analyst", "reply_to_message_id": None, "forwarded_from": None, "media_type": None,
        "text": "Сравнение top_k в retrieval: топ-3 даёт лучший precision, топ-10 — лучший recall. Для нашего стенда оптимально топ-5: достаточно контекста для генерации и не перегружает промпт.",
    },
    {
        "channel_id": "1001", "channel_name": "telegram-research", "message_id": "5030",
        "date": "2026-07-03", "author": "admin", "reply_to_message_id": None, "forwarded_from": None, "media_type": None,
        "text": "Оценка качества на синтетических вопросах: генерируем вопросы по постам через LLM, затем проверяем находит ли retrieval нужный пост. Автоматическая оценка без ручной разметки — подходит для итерационных экспериментов.",
    },
    {
        "channel_id": "1002", "channel_name": "ml-notes", "message_id": "6029",
        "date": "2026-07-03", "author": "analyst", "reply_to_message_id": None, "forwarded_from": None, "media_type": None,
        "text": "HuggingFace datasets для бенчмаркинга RAG на русском: MKQA, mMARCO-ru, RuBQ. Используем подмножество для калибровки retrieval перед тестом на реальном Telegram-архиве.",
    },
    {
        "channel_id": "1001", "channel_name": "telegram-research", "message_id": "5031",
        "date": "2026-07-04", "author": "researcher", "reply_to_message_id": None, "forwarded_from": None, "media_type": None,
        "text": "Перевели конфигурацию на YAML вместо .env: удобнее читать иерархию параметров, проще документировать. secrets.yaml вынесен отдельно и добавлен в .gitignore для безопасности.",
    },
    {
        "channel_id": "1002", "channel_name": "ml-notes", "message_id": "6030",
        "date": "2026-07-04", "author": "analyst", "reply_to_message_id": None, "forwarded_from": None, "media_type": None,
        "text": "Qdrant поддерживает payload filtering в векторном поиске нативно. Запрос: {vector: [...], filter: {must: [{key: channel_name, match: {value: ml-notes}}]}}. Быстрее чем post-filter в FAISS.",
    },
    {
        "channel_id": "1001", "channel_name": "telegram-research", "message_id": "5032",
        "date": "2026-07-05", "author": "admin", "reply_to_message_id": None, "forwarded_from": None, "media_type": None,
        "text": "Проверили работу при отключённом Ollama: reranker и генерация gracefully деградируют — показываем найденные фрагменты без LLM-ответа. Стенд остаётся полезным даже без генерации.",
    },
    {
        "channel_id": "1002", "channel_name": "ml-notes", "message_id": "6031",
        "date": "2026-07-05", "author": "analyst", "reply_to_message_id": None, "forwarded_from": None, "media_type": None,
        "text": "Мультиканальный индекс: объединяем посты из нескольких Telegram-каналов в один FAISS. Поиск по всем каналам сразу с возможностью фильтрации по channel_name через metadata. Работает корректно.",
    },
    {
        "channel_id": "1001", "channel_name": "telegram-research", "message_id": "5033",
        "date": "2026-07-06", "author": "researcher", "reply_to_message_id": None, "forwarded_from": None, "media_type": None,
        "text": "Обнаружили: посты с emoji в начале получают худший embedding — токенизатор разбивает Unicode-символы на суб-токены. Предобработка: убираем emoji из начала текста перед embedding, оставляем в сыром поле.",
    },
    {
        "channel_id": "1002", "channel_name": "ml-notes", "message_id": "6032",
        "date": "2026-07-06", "author": "analyst", "reply_to_message_id": None, "forwarded_from": None, "media_type": None,
        "text": "Caching embeddings: сохраняем вычисленные векторы в pickle-файл. При повторном запуске с теми же документами — загружаем кэш и пропускаем embedding. Экономим 3 минуты при разработке.",
    },
    {
        "channel_id": "1001", "channel_name": "telegram-research", "message_id": "5034",
        "date": "2026-07-07", "author": "admin", "reply_to_message_id": None, "forwarded_from": None, "media_type": None,
        "text": "Добавили аргумент --query в CLI для передачи запроса без редактирования кода. Теперь можно автоматизировать серию тестов скриптом, передавая разные запросы через subprocess.",
    },
    {
        "channel_id": "1002", "channel_name": "ml-notes", "message_id": "6033",
        "date": "2026-07-07", "author": "analyst", "reply_to_message_id": None, "forwarded_from": None, "media_type": None,
        "text": "Granite-embedding от IBM: 30M параметров для английского, 278M для мультиязычного. Вариант 30M в 2 раза быстрее all-MiniLM при схожем качестве на английском. Для русских текстов берём 278M версию.",
    },
    {
        "channel_id": "1001", "channel_name": "telegram-research", "message_id": "5035",
        "date": "2026-07-08", "author": "researcher", "reply_to_message_id": None, "forwarded_from": None, "media_type": None,
        "text": "Тест query expansion: переформулируем запрос в 3 вариантах через LLM, ищем по каждому, объединяем результаты через RRF. Recall@10 вырос с 0.76 до 0.84. Цена — 3x время поиска.",
    },
    {
        "channel_id": "1002", "channel_name": "ml-notes", "message_id": "6034",
        "date": "2026-07-08", "author": "analyst", "reply_to_message_id": None, "forwarded_from": None, "media_type": None,
        "text": "LangChain LCEL (LangChain Expression Language) для построения цепочек: retriever | prompt | llm | parser. Более декларативно чем ручной код, легче тестировать отдельные компоненты.",
    },
    {
        "channel_id": "1001", "channel_name": "telegram-research", "message_id": "5036",
        "date": "2026-07-09", "author": "admin", "reply_to_message_id": None, "forwarded_from": None, "media_type": None,
        "text": "Хранение индекса FAISS на диске: faiss.write_index() сохраняет бинарный файл, faiss.read_index() загружает. Отдельно сохраняем маппинг id→Document в JSON. Полная персистентность без базы данных.",
    },
    {
        "channel_id": "1002", "channel_name": "ml-notes", "message_id": "6035",
        "date": "2026-07-09", "author": "analyst", "reply_to_message_id": None, "forwarded_from": None, "media_type": None,
        "text": "Тест: насколько важен reranker при малом корпусе? На 100 документах разница между hybrid без reranker и с reranker — менее 5%. На 5000 документах reranker даёт +12% к MRR. Важен при масштабе.",
    },
    {
        "channel_id": "1001", "channel_name": "telegram-research", "message_id": "5037",
        "date": "2026-07-10", "author": "researcher", "reply_to_message_id": None, "forwarded_from": None, "media_type": None,
        "text": "Анализ тематик в архиве: кластеризуем эмбеддинги через k-means, смотрим на центроиды. Telegram-канал о ML имеет явные кластеры: модели, инструменты, карьера, новости индустрии.",
    },
    {
        "channel_id": "1002", "channel_name": "ml-notes", "message_id": "6036",
        "date": "2026-07-10", "author": "analyst", "reply_to_message_id": None, "forwarded_from": None, "media_type": None,
        "text": "langchain-postgres использует psycopg3, не psycopg2. Убедитесь что установлен psycopg[binary] а не psycopg2-binary. Ошибка import была именно из-за этого при первом запуске с pgvector.",
    },
    {
        "channel_id": "1001", "channel_name": "telegram-research", "message_id": "5038",
        "date": "2026-07-11", "author": "admin", "reply_to_message_id": None, "forwarded_from": None, "media_type": None,
        "text": "Добавили поддержку нескольких запросов в одном запуске: передаём список вопросов, получаем таблицу с результатами по каждому. Удобно для batch-оценки качества retrieval на тестовом наборе.",
    },
    {
        "channel_id": "1002", "channel_name": "ml-notes", "message_id": "6037",
        "date": "2026-07-11", "author": "analyst", "reply_to_message_id": None, "forwarded_from": None, "media_type": None,
        "text": "mxbai-embed-large (335M) от MixedBread показывает отличные результаты на MTEB. На русском тексте чуть хуже bge-m3, но быстрее. Хороший выбор если нужен баланс между качеством и скоростью.",
    },
    {
        "channel_id": "1001", "channel_name": "telegram-research", "message_id": "5039",
        "date": "2026-07-12", "author": "researcher", "reply_to_message_id": None, "forwarded_from": None, "media_type": None,
        "text": "Нашли проблему с датами в Telegram JSON: некоторые сообщения имеют date в формате Unix timestamp, другие — ISO 8601. Нормализуем всё в ISO 8601 при ingestion через dateutil.parser.parse.",
    },
    {
        "channel_id": "1002", "channel_name": "ml-notes", "message_id": "6038",
        "date": "2026-07-12", "author": "analyst", "reply_to_message_id": None, "forwarded_from": None, "media_type": None,
        "text": "RAG hallucination benchmark: 15% ответов Qwen2.5:3b содержат факты не из контекста при температуре 0.7. При temperature=0.1 — только 3%. Для архивных систем температуру держим минимальной.",
    },
    {
        "channel_id": "1001", "channel_name": "telegram-research", "message_id": "5040",
        "date": "2026-07-13", "author": "admin", "reply_to_message_id": None, "forwarded_from": None, "media_type": None,
        "text": "Итоговая конфигурация для дипломного стенда: bge-m3 для эмбеддингов, FAISS для хранения, гибридный поиск (BM25 + dense) с RRF fusion, reranker через Qwen2.5:3b, генерация через тот же Qwen.",
    },
    {
        "channel_id": "1002", "channel_name": "ml-notes", "message_id": "6039",
        "date": "2026-07-13", "author": "analyst", "reply_to_message_id": None, "forwarded_from": None, "media_type": None,
        "text": "Сравнение всех векторных бэкендов по итогам тестов: для локального использования FAISS оптимален, для production с SQL-фильтрами — pgvector, для высоконагруженного сервиса — Qdrant.",
    },
    {
        "channel_id": "1001", "channel_name": "telegram-research", "message_id": "5041",
        "date": "2026-07-14", "author": "researcher", "reply_to_message_id": None, "forwarded_from": None, "media_type": None,
        "text": "Нормализованный текст для эмбеддинга: убираем URL, лишние пробелы и переносы строк. Сырой текст сохраняем в raw_text. Для retrieval используем normalized_text, для отображения — raw_text.",
    },
    {
        "channel_id": "1002", "channel_name": "ml-notes", "message_id": "6040",
        "date": "2026-07-14", "author": "analyst", "reply_to_message_id": None, "forwarded_from": None, "media_type": None,
        "text": "Для дипломной работы важно показать: 1) retrieval оценивается отдельно от генерации, 2) hybrid лучше каждого компонента, 3) reranker улучшает порядок. Три чётких тезиса с числами из экспериментов.",
    },
    {
        "channel_id": "1001", "channel_name": "telegram-research", "message_id": "5042",
        "date": "2026-07-15", "author": "admin", "reply_to_message_id": None, "forwarded_from": None, "media_type": None,
        "text": "Финальный бенчмарк на реальном канале moving_to_ds (1200 постов): Recall@5 лексический=0.41, dense=0.68, hybrid=0.79, hybrid+rerank=0.83. Прирост от каждого этапа подтверждает архитектурные решения.",
    },
    {
        "channel_id": "1002", "channel_name": "ml-notes", "message_id": "6041",
        "date": "2026-07-15", "author": "analyst", "reply_to_message_id": None, "forwarded_from": None, "media_type": None,
        "text": "Хранение результатов экспериментов: каждый запуск пишем в JSON-лог с параметрами конфигурации и метриками. Сравниваем runs через pandas. Простой способ отслеживать прогресс без MLflow.",
    },
]
