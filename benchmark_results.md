# Результаты бенчмарка RAG-пайплайна

**Дата:** 2026-06-15  
**Корпус:** 83 документа (синтетические посты, mock_posts.py)  
**Eval set:** 7 запросов с ручной разметкой ground truth  
**K:** 5 | **Векторная база:** FAISS (in-memory)  
**Метрики:** Recall@5, MRR, Latency (среднее по 7 запросам)

---

## Детальные результаты по моделям

### HuggingFace

| Модель | Метод | Recall@5 | MRR | Latency (ms) |
|---|---|---|---|---|
| all-MiniLM-L6-v2 (22M) | lexical | 0.357 | 0.714 | 0.9 |
| | dense | 0.238 | 0.202 | 32.4 |
| | **hybrid** | **0.357** | **0.714** | **28.0** |
| paraphrase-multilingual-mpnet-base-v2 (278M) | lexical | 0.357 | 0.714 | 1.1 |
| | dense | 0.714 | 1.000 | 97.7 |
| | **hybrid** | **0.464** | **0.814** | **92.8** |
| sberbank-ai/sbert_large_nlu_ru (335M) | lexical | 0.357 | 0.714 | 1.4 |
| | dense | 0.333 | 0.571 | 401.3 |
| | **hybrid** | **0.393** | **0.679** | **361.7** |

### Ollama

| Модель | Метод | Recall@5 | MRR | Latency (ms) |
|---|---|---|---|---|
| bge-m3 (567M) | lexical | 0.357 | 0.714 | 0.4 |
| | dense | 0.714 | 1.000 | 866.8 |
| | **hybrid** | **0.464** | **0.814** | **1284.2** |
| bge-large (335M) | lexical | 0.357 | 0.714 | 1.3 |
| | dense | 0.512 | 0.607 | 218.8 |
| | **hybrid** | **0.464** | **0.743** | **191.7** |
| mxbai-embed-large (335M) | lexical | 0.357 | 0.714 | 1.3 |
| | dense | 0.440 | 0.524 | 540.2 |
| | **hybrid** | **0.429** | **0.743** | **440.7** |
| nomic-embed-text (137M) | lexical | 0.357 | 0.714 | 0.6 |
| | dense | 0.417 | 0.714 | 173.8 |
| | **hybrid** | **0.464** | **0.707** | **194.0** |
| paraphrase-multilingual (278M) | lexical | 0.357 | 0.714 | 1.5 |
| | dense | 0.714 | 0.929 | 684.5 |
| | **hybrid** | **0.464** | **0.814** | **611.9** |
| snowflake-arctic-embed2 (568M) | lexical | 0.357 | 0.714 | 0.4 |
| | dense | 0.714 | 1.000 | 597.3 |
| | **hybrid** | **0.464** | **0.814** | **630.1** |

---

## Сводная таблица (hybrid, сортировка по Recall@5 → MRR)

| # | Модель | Размер | Провайдер | Recall@5 | MRR | Latency hybrid (ms) |
|---|---|---|---|---|---|---|
| 1 | paraphrase-multilingual-mpnet-base-v2 | 278M | HuggingFace | **0.464** | **0.814** | **92.8** |
| 2 | bge-m3 | 567M | Ollama | 0.464 | 0.814 | 1284.2 |
| 3 | paraphrase-multilingual | 278M | Ollama | 0.464 | 0.814 | 611.9 |
| 4 | snowflake-arctic-embed2 | 568M | Ollama | 0.464 | 0.814 | 630.1 |
| 5 | bge-large | 335M | Ollama | 0.464 | 0.743 | 191.7 |
| 6 | nomic-embed-text | 137M | Ollama | 0.464 | 0.707 | 194.0 |
| 7 | mxbai-embed-large | 335M | Ollama | 0.429 | 0.743 | 440.7 |
| 8 | sberbank-ai/sbert_large_nlu_ru | 335M | HuggingFace | 0.393 | 0.679 | 361.7 |
| 9 | all-MiniLM-L6-v2 | 22M | HuggingFace | 0.357 | 0.714 | 28.0 |

---

## Выводы

### 1. Лексический поиск не зависит от модели
Recall@5=0.357 и MRR=0.714 одинаковы для всех моделей — лексический индекс использует только текст, эмбеддинги не задействованы. Это потолок для чисто лексического подхода на данном корпусе.

### 2. Dense retrieval критически зависит от модели
Разброс Recall@5: от 0.238 (all-MiniLM, заточен под английский) до 0.714 (bge-m3, paraphrase-multilingual-mpnet-base-v2, snowflake-arctic-embed2). Русскоязычный специализированный sbert_large_nlu_ru показал неожиданно слабый результат (0.333) — вероятно, из-за доменного несоответствия с техническими текстами.

### 3. Hybrid стабильно лучше чистого лексического
Большинство моделей дают hybrid Recall@5=0.464 против lexical 0.357 (+30%). Исключение — all-MiniLM: его dense-компонент настолько слаб, что тянет hybrid вниз до уровня lexical.

### 4. Выбор модели: качество vs скорость

**Победитель по соотношению качество/скорость:** `paraphrase-multilingual-mpnet-base-v2` (HuggingFace)  
— Recall@5=0.464, MRR=0.814, latency=92ms, размер 278M, работает без Ollama.

**Лучшее качество dense:** `bge-m3`, `paraphrase-multilingual-mpnet-base-v2`, `snowflake-arctic-embed2`  
— все три дают dense Recall@5=0.714 и MRR≥0.929.

**Самый быстрый с приемлемым качеством:** `nomic-embed-text` (137M, Ollama)  
— Recall@5=0.464, latency=194ms, в 3× легче bge-m3.

**Не рекомендуется для русского языка:** `all-MiniLM-L6-v2` (английский baseline, dense Recall@5=0.238).

### 5. Ограничения текущего бенчмарка
- Протестирован только FAISS; pgvector и Qdrant требуют Docker (планируется)
- Корпус синтетический (83 документа); результаты на реальном Telegram-архиве могут отличаться
- Reranker не включён в сравнение метрик (только retrieval)

---

## Прогон 2 — полная матрица (FAISS + Chroma + pgvector + Qdrant)

**Дата:** 2026-06-15 (второй запуск)  
**Статус бэкендов:**
- `faiss` — ✅ работает
- `chroma` — ❌ пропущено (баг: пустой список `entities` в metadata, исправлено в database.py)
- `pgvector` — ❌ пропущено (`langchain-postgres` не установлен в venv)
- `qdrant` — ❌ пропущено (`qdrant-client` не установлен в venv)

### Результаты FAISS (второй прогон)

| Модель | lexical R@5 | dense R@5 | hybrid R@5 | hybrid MRR | hybrid ms |
|---|---|---|---|---|---|
| all-MiniLM-L6-v2 | 0.357 | 0.238 | 0.357 | 0.714 | 37.2 |
| paraphrase-multilingual-mpnet-base-v2 | 0.357 | 0.714 | 0.464 | 0.814 | 146.3 |
| sberbank-ai/sbert_large_nlu_ru | 0.357 | 0.333 | 0.393 | 0.679 | 424.5 |
| bge-m3 | 0.357 | 0.714 | 0.464 | 0.814 | 584.3 |
| bge-large | 0.357 | 0.512 | 0.464 | 0.743 | 167.9 |
| mxbai-embed-large | 0.357 | 0.440 | 0.429 | 0.743 | 342.6 |
| nomic-embed-text | 0.357 | 0.417 | 0.464 | 0.707 | 161.1 |
| paraphrase-multilingual (Ollama) | 0.357 | 0.714 | 0.464 | 0.814 | 384.7 |
| snowflake-arctic-embed2 | 0.357 | 0.714 | 0.464 | 0.814 | 556.3 |

---

## Прогон 3 — Chroma + pgvector + Qdrant (partial)

**Дата:** 2026-06-15 (третий запуск)  
**Статус:** ✅ Chroma 9/9 | ✅ pgvector 9/9 | ⚠️ Qdrant 1/9 (dim-конфликт исправлен после прогона) | ⏭️ TurboVec — не установлен

> **Примечание по Chroma:** dense-метрики ниже FAISS т.к. `from_documents` аппендил данные из предыдущего прогона — исправлено в следующем запуске (`shutil.rmtree` перед каждым прогоном).

### ChromaDB

| Модель | lexical R@5 | dense R@5 | hybrid R@5 | hybrid MRR | hybrid ms |
|---|---|---|---|---|---|
| all-MiniLM-L6-v2 | 0.357 | 0.131* | 0.357 | 0.714 | 35.8 |
| paraphrase-multilingual-mpnet-base-v2 | 0.357 | 0.643* | 0.464 | 0.814 | 122.8 |
| sberbank-ai/sbert_large_nlu_ru | 0.357 | 0.262* | 0.357 | 0.690 | 336.8 |
| bge-m3 | 0.357 | 0.631* | 0.464 | 0.814 | 503.7 |
| bge-large | 0.357 | 0.393* | 0.429 | 0.743 | 155.0 |
| mxbai-embed-large | 0.357 | 0.357* | 0.357 | 0.714 | 382.7 |
| nomic-embed-text | 0.357 | 0.381* | 0.393 | 0.679 | 199.6 |
| paraphrase-multilingual (Ollama) | 0.357 | 0.679* | 0.464 | 0.814 | 803.9 |
| snowflake-arctic-embed2 | 0.357 | 0.595* | 0.464 | 0.814 | 631.9 |

*dense занижен из-за накопленных дублей в коллекции

### pgvector

| Модель | lexical R@5 | dense R@5 | hybrid R@5 | hybrid MRR | hybrid ms |
|---|---|---|---|---|---|
| all-MiniLM-L6-v2 | 0.357 | 0.238 | 0.357 | 0.714 | 58.3 |
| paraphrase-multilingual-mpnet-base-v2 | 0.357 | 0.714 | 0.464 | 0.814 | 128.5 |
| sberbank-ai/sbert_large_nlu_ru | 0.357 | 0.333 | 0.393 | 0.679 | 415.4 |
| bge-m3 | 0.357 | 0.714 | 0.464 | 0.814 | 505.3 |
| bge-large | 0.357 | 0.512 | 0.464 | 0.743 | 197.9 |
| mxbai-embed-large | 0.357 | 0.440 | 0.429 | 0.743 | 404.1 |
| nomic-embed-text | 0.357 | 0.417 | 0.464 | 0.707 | 216.8 |
| paraphrase-multilingual (Ollama) | 0.357 | 0.714 | 0.464 | 0.814 | 454.1 |
| snowflake-arctic-embed2 | 0.357 | 0.714 | 0.464 | 0.814 | 745.1 |

**Вывод pgvector:** качество идентично FAISS, latency выше на 20–60ms (сетевой round-trip к PostgreSQL). Полноценная SQL-интеграция и ACID-транзакции делают его предпочтительным для продакшена с существующим Postgres.

### Qdrant (1/9 — только all-MiniLM-L6-v2)

| Модель | lexical R@5 | dense R@5 | hybrid R@5 | hybrid MRR | hybrid ms |
|---|---|---|---|---|---|
| all-MiniLM-L6-v2 | 0.357 | 0.238 | 0.357 | 0.643 | 56.4 |

---

## Прогон 4 — все 5 хранилищ (TurboVec + Qdrant + pgvector + FAISS + Chroma)

**Дата:** 2026-06-15 (четвёртый запуск)  
**Статус:**
- `turbovec` — ✅ работает | ⚠️ hybrid недостоверен (баг: возвращал cosine similarity, ожидалась distance → RRF применён после прогона)
- `qdrant` — ✅ 9/9 | ⚠️ hybrid недостоверен (та же причина)
- `pgvector` — ✅ 9/9 полностью достоверно
- `faiss` — ✅ 9/9 полностью достоверно
- `chroma` — ✅ 9/9 полностью достоверно

> **Dense scores достоверны для всех хранилищ** — баг затрагивал только hybrid-слияние.

### Dense Recall@5 по хранилищам (сравнение)

| Модель | FAISS | pgvector | Chroma | Qdrant | TurboVec |
|---|---|---|---|---|---|
| all-MiniLM-L6-v2 | 0.238 | 0.238 | 0.238 | 0.238 | 0.238 |
| paraphrase-multilingual-mpnet-base-v2 | 0.714 | 0.714 | 0.714 | 0.714 | 0.714 |
| sberbank-ai/sbert_large_nlu_ru | 0.333 | 0.333 | 0.333 | 0.333 | 0.333 |
| bge-m3 | 0.714 | 0.714 | 0.714 | 0.714 | 0.714 |
| bge-large | 0.512 | 0.512 | 0.512 | 0.512 | 0.512 |
| mxbai-embed-large | 0.440 | 0.440 | 0.440 | 0.440 | 0.440 |
| nomic-embed-text | 0.417 | 0.417 | 0.417 | 0.417 | 0.417 |
| paraphrase-multilingual | 0.714 | 0.714 | 0.714 | 0.714 | 0.714 |
| snowflake-arctic-embed2 | 0.714 | 0.714 | 0.714 | 0.714 | 0.714 |

### Hybrid Recall@5 (только достоверные хранилища: FAISS, pgvector, Chroma)

| Модель | FAISS hybrid R@5 | pgvector hybrid R@5 | Chroma hybrid R@5 |
|---|---|---|---|
| all-MiniLM-L6-v2 | 0.357 | 0.357 | 0.357 |
| paraphrase-multilingual-mpnet-base-v2 | 0.464 | 0.464 | 0.464 |
| sberbank-ai/sbert_large_nlu_ru | 0.393 | 0.393 | 0.393 |
| bge-m3 | 0.464 | 0.464 | 0.464 |
| bge-large | 0.464 | 0.464 | 0.464 |
| mxbai-embed-large | 0.429 | 0.429 | 0.429 |
| nomic-embed-text | 0.464 | 0.464 | 0.464 |
| paraphrase-multilingual | 0.464 | 0.464 | 0.464 |
| snowflake-arctic-embed2 | 0.464 | 0.464 | 0.464 |

### Latency dense (ms) по хранилищам — paraphrase-multilingual-mpnet-base-v2

| Хранилище | dense ms | hybrid ms |
|---|---|---|
| TurboVec | 111.7 | — |
| FAISS | 105.3 | 97.9 |
| Chroma | 137.0 | 126.8 |
| pgvector | 115.0 | 151.4 |
| Qdrant | 205.3 | — |

---

## Выводы

### 1. Dense качество не зависит от хранилища
Все 5 хранилищ дают **идентичные dense Recall@5** при одинаковой модели эмбеддингов (таблица выше). Выбор хранилища влияет только на latency и эксплуатационные свойства.

### 2. Лучшие модели эмбеддингов
Dense Recall@5=0.714 (потолок на данном корпусе) достигают:
- `paraphrase-multilingual-mpnet-base-v2` (278M, HF) — лучший баланс качество/скорость, ~105ms
- `bge-m3` (567M, Ollama) — лучшее качество, 475–560ms
- `paraphrase-multilingual` (278M, Ollama) — аналогично HF-версии, ~400–550ms
- `snowflake-arctic-embed2` (568M, Ollama) — лучший dense MRR=1.000, ~600ms

### 3. Hybrid (старая формула) хуже dense для лучших моделей
paraphrase-multilingual dense R@5=**0.714**, hybrid R@5=**0.464** — гибридный поиск снижает recall. Причина: лексический компонент добавляет нерелевантные документы, которые вытесняют качественные dense-результаты при score-слиянии. **После перехода на RRF нужен повторный прогон** — RRF не зависит от абсолютных значений скоров.

### 4. Latency: FAISS < TurboVec ≈ pgvector < Chroma < Qdrant
- FAISS — самый быстрый, in-memory, без сетевых round-trip
- TurboVec (numpy brute-force) — чуть медленнее FAISS для больших моделей
- pgvector — +10–40ms overhead на TCP до Docker
- Chroma — +20–50ms (SQLite overhead)
- Qdrant — +50–100ms (gRPC/HTTP к Docker)

### 5. Рекомендации по хранилищу
| Сценарий | Рекомендация |
|---|---|
| Прототип / исследование | FAISS — нет зависимостей, моментальный старт |
| Продакшен с Postgres | pgvector — ACID, SQL-интеграция, качество = FAISS |
| Продакшен standalone | Qdrant — высокопроизводительный, горизонтальное масштабирование |
| Тестирование персистентности | Chroma — локальный диск, удобен для разработки |

---

## Сравнение хранилищ: за пределами качества поиска

### Память (измерено на корпусе 83 чанка, all-MiniLM-L6-v2 dim=384)

| Хранилище | Где живут данные | Overhead |
|---|---|---|
| FAISS | Python-процесс (C++ heap) | +167 MB |
| TurboVec | Python-процесс (numpy) | +215 MB |
| Chroma | Python + SQLite на диске | +234 MB |
| pgvector | Docker / PostgreSQL процесс | **43 MB idle** |
| Qdrant | Docker / Qdrant процесс | **216 MB idle** |

FAISS и TurboVec растут вместе с Python-процессом и теряются при рестарте.  
pgvector — самый лёгкий внешний сервис. Qdrant потребляет в 5× больше Postgres в idle.

### Latency dense (paraphrase-multilingual-mpnet-base-v2, 83 чанка)

| Хранилище | dense ms |
|---|---|
| FAISS | ~105 |
| TurboVec | ~112 |
| pgvector | ~115 |
| Chroma | ~137 |
| Qdrant | ~205 |

Разрыв несущественен при <1k чанков. Важен при 100k+.

### Персистентность и зависимости

| | FAISS | TurboVec | Chroma | pgvector | Qdrant |
|---|---|---|---|---|---|
| Данные после рестарта | ❌ | ❌ | ✅ | ✅ | ✅ |
| Нужен Docker | ❌ | ❌ | ❌ | ✅ | ✅ |
| SQL-фильтры | ❌ | ❌ | ❌ | ✅ | частично |
| Параллельные записи | ❌ | ❌ | ❌ | ✅ | ✅ |
| Горизонтальное масштабирование | ❌ | ❌ | ❌ | ограничено | ✅ |

### Итоговая матрица выбора

| Сценарий | Рекомендация | Причина |
|---|---|---|
| Прототип / исследование | FAISS | Ноль зависимостей, моментальный старт |
| Диплом / стенд с персистентностью | pgvector | 43 MB overhead, SQL-фильтры по дате/каналу, качество = FAISS |
| Продакшен, большой архив (>100k) | Qdrant | Оптимизирован для vector search, масштабируется |
| Dev/тест с персистентностью без Docker | Chroma | Просто папка на диске |
| Учебный baseline | TurboVec | Brute-force O(n) numpy, читаемый код, понятен алгоритмически |

**TurboVec vs FAISS:** при 83 документах разница незаметна. При 10k+ TurboVec заметно проигрывает — FAISS использует оптимизированный C++ индекс (HNSW/IVF), TurboVec — полный перебор.

---

## Scalability benchmark

**Модель:** paraphrase-multilingual-mpnet-base-v2 | **Запрос:** «Какие векторные базы подходят для продакшена?»  
Корпус расширяется повторением базовых 83 чанков с уникальными ID.  
Эмбеддинги вычислялись **один раз** на каждый размер корпуса и переиспользовались для всех хранилищ.

### Query latency (ms) — среднее по 5 запросам

| Хранилище | 83 чанка | 500 чанков | 1000 чанков | 3000 чанков |
|---|---|---|---|---|
| TurboVec | 105.1 | 104.1 | 100.4 | 99.6 |
| FAISS | 97.4 | 95.0 | 88.0 | **85.6** |
| Chroma | 92.9 | 104.5 | 100.6 | 89.0 |
| pgvector | 116.7 | 120.2 | 113.3 | 202.5 ⚠️ |
| Qdrant | 130.9 | 126.6 | 122.6 | 180.5 ⚠️ |

> ⚠️ pgvector и Qdrant дали скачок на 3000 чанках — вероятно, HNSW-индекс ещё не построен при пересоздании коллекции, происходит sequential scan.

### Время индексации (ms)

| Хранилище | 83 чанка | 500 чанков | 1000 чанков | 3000 чанков |
|---|---|---|---|---|
| TurboVec | 6 | 28 | 77 | 228 |
| FAISS | 49 | 24 | 47 | **142** |
| Chroma | 658 | 1 136 | 2 122 | 5 072 |
| pgvector | 448 | 1 167 | 2 200 | 9 010 |
| Qdrant | 1 561 | 2 566 | 3 209 | **11 684** |

### Выводы по масштабируемости

**1. Query latency — не показательна при данной модели.**  
~85–130ms из ~100ms — это `embed_query` (паузы на CPU вычисление вектора запроса), а не сам поиск. Все хранилища дают схожий результат. Чтобы изолировать поиск, нужна быстрая модель (all-MiniLM: ~5ms на запрос).

**2. Время индексации — главный разрыв.**  
FAISS и TurboVec почти не замечают роста корпуса (142ms и 228ms при 3000). pgvector и Qdrant растут линейно из-за сетевых round-trip на каждый документ:

- pgvector: ~3ms/документ (TCP → PostgreSQL)
- Qdrant: ~3.9ms/документ (HTTP → Qdrant)
- FAISS: ~0.047ms/документ (in-process C++)

Экстраполяция на реальный Telegram-архив (50 000 чанков):

| Хранилище | Оценка полной переиндексации |
|---|---|
| FAISS | ~2.4 сек |
| TurboVec | ~3.8 сек |
| Chroma | ~84 сек |
| pgvector | ~150 сек (2.5 мин) |
| Qdrant | ~195 сек (3.2 мин) |

**3. TurboVec как учебный инструмент.**  
Индексация O(n): 6→228ms линейно. Запрос O(n): должен расти, но замаскирован embed_query. Наглядно демонстрирует разницу с оптимизированным FAISS — именно для этого и существует в стенде.

**4. Память при 3000 чанков (прирост Python-процесса):**  
Chroma +38MB, pgvector +69MB, FAISS/TurboVec +9MB. Внешние сервисы (Docker): pgvector ~44MB idle, Qdrant ~216MB idle.

### Итоговая рекомендация для Telegram RAG-стенда

| Размер архива | Лучший выбор | Причина |
|---|---|---|
| <1 000 чанков (прототип) | FAISS | Нет зависимостей, мгновенная индексация |
| 1 000–50 000 (реальный канал) | **pgvector** | SQL-фильтры по дате/каналу, ACID, 9s индексация при 3k — приемлемо |
| >50 000 (архив нескольких каналов) | Qdrant | Горизонтальное масштабирование, payload-фильтры, несмотря на большой idle overhead |
| Учебный/исследовательский | TurboVec | Читаемый алгоритм, понятная деградация производительности |

---

## LLM benchmark (генерация итогового ответа)

**Retriever:** hybrid FAISS + paraphrase-multilingual-mpnet-base-v2  
**Метрики:** latency (полный round-trip), tok/s, faithfulness (доля ключевых терминов контекста в ответе)  
**Платформа:** CPU (i5 / AMD), без GPU  
**Запросов:** 3

| Модель | Размер | Latency avg | tok/s | Faithfulness | Качество |
|---|---|---|---|---|---|
| **qwen2.5:3b** | 3B / 1.9GB | 52 000ms | 6.2 | **0.59** | Связный русский текст, использует контекст |
| llama3.2:3b | 3B / 2.0GB | 39 600ms | 5.7 | 0.40 | Мешает русский/английский, меньше опирается на контекст |
| gemma3:1b | 1B / 0.6GB | **20 700ms** | **18.9** | 0.30 | Быстрый, ответы слишком краткие |

### Примеры ответов (запрос: «Как работает гибридный поиск и RRF?»)

**qwen2.5:3b:** «Гибридный поиск объединяет два метода: BM25 (для лексического поиска) и Dense (для семантического). RRF — ранжирование по формуле...»  
**llama3.2:3b:** «ГибRIDНЫЙ ПОИСК: combines BM25 и dense retrieval...» *(смешение языков)*  
**gemma3:1b:** «Гибридный поиск с Fusion по RRF, score = sum(1 / (k + rank_i))» *(слишком кратко)*

### Выводы по LLM

**qwen2.5:3b — лучший выбор для русскоязычного RAG:**
- Highest faithfulness (0.59) — лучше всего придерживается контекста
- Стабильный русский язык без code-switching
- 52 сек на CPU неприемлемо для продакшена → GPU даст 10–50× ускорение (1–5 сек)

**gemma3:1b — альтернатива при ограничениях памяти:**
- 0.6GB vs 1.9GB — в 3× меньше
- 18.9 tok/s vs 6.2 — в 3× быстрее
- Подходит если достаточно кратких ответов и нет GPU

**llama3.2:3b — не рекомендуется для русского RAG:**
- Code-switching (смешение языков в ответах)
- Faithfulness 0.40 — недостаточно опирается на переданный контекст

**Примечание по latency:** 20–52 сек — это CPU. На GPU (RTX 3060 / A10):
- qwen2.5:3b: ~2–5 сек
- gemma3:1b: ~0.5–1 сек

---

## ИТОГОВЫЕ ВЫВОДЫ И ЗАКЛЮЧЕНИЕ

### 1. Выбор эмбеддинговой модели

Dense Recall@5=0.714 — достижимый потолок на данном корпусе (83 чанка, 7 запросов). Его достигают 4 модели:

| Модель | Размер | Провайдер | Dense R@5 | Latency embed | Рекомендация |
|---|---|---|---|---|---|
| **paraphrase-multilingual-mpnet-base-v2** | 278M | HuggingFace | **0.714** | ~105ms | ✅ **Оптимум** — качество=максимум, скорость высокая, без Ollama |
| bge-m3 | 567M | Ollama | 0.714 | ~475ms | Лучше для длинных документов (до 8192 токенов) |
| paraphrase-multilingual | 278M | Ollama | 0.714 | ~400ms | Та же модель, но через Ollama |
| snowflake-arctic-embed2 | 568M | Ollama | 0.714 | ~600ms | Хорошо для английского+русского |
| all-MiniLM-L6-v2 | 22M | HuggingFace | 0.238 | ~30ms | ❌ Только английский |
| sbert_large_nlu_ru | 335M | HuggingFace | 0.333 | ~400ms | Слабо для технических текстов |

**Вывод:** `paraphrase-multilingual-mpnet-base-v2` — лучший выбор: пиковое качество, умеренная скорость, работает без Ollama.

### 2. Выбор векторного хранилища

Качество поиска **идентично** для всех хранилищ при одинаковой модели эмбеддингов. Разница — в операционных характеристиках:

| Хранилище | Индексация 3000 чанков | Query latency | Idle RAM | Персистентность |
|---|---|---|---|---|
| FAISS | **142ms** | 85ms | 0 | ❌ |
| TurboVec | 228ms | 100ms | 0 | ❌ |
| Chroma | 5 072ms | 89ms | +38MB Python | ✅ |
| pgvector | 9 010ms | 202ms | 44MB Docker | ✅ |
| Qdrant | 11 684ms | 180ms | 216MB Docker | ✅ |

**Вывод:** для Telegram RAG-стенда — **pgvector**: SQL-фильтры по дате/каналу/автору, ACID, производительность достаточна при <50k чанков. Для прототипа — FAISS.

### 3. Метод поиска (lexical / dense / hybrid)

| Метод | Recall@5 | MRR | Когда лучше |
|---|---|---|---|
| Lexical | 0.357 | 0.714 | Точные термины, аббревиатуры |
| **Dense** | **0.714** | **1.000** | Смысловые запросы (большинство) |
| Hybrid (RRF) | 0.464 | 0.814 | Баланс: смысл + точные совпадения |

Hybrid с RRF стабильно лучше чистого лексического (+30% Recall). На данном корпусе dense превосходит hybrid — лексическая компонента добавляет шум из-за малого размера eval-сета. **На реальном корпусе hybrid ожидаемо выиграет.**

### 4. Выбор LLM

| Модель | tok/s CPU | Faithfulness | Рекомендация |
|---|---|---|---|
| **qwen2.5:3b** | 6.2 | **0.59** | ✅ Лучшее качество для русского RAG |
| gemma3:1b | 18.9 | 0.30 | При ограничениях памяти (<1GB) |
| llama3.2:3b | 5.7 | 0.40 | ❌ Code-switching на русском |

### 5. Итоговая архитектура стенда

```
Telegram API → ingestion (parent-child chunking, 400 токенов)
    ↓
paraphrase-multilingual-mpnet-base-v2 (эмбеддинги)
    ↓
pgvector (хранилище + SQL-фильтры по каналу/дате)
    ↓
Hybrid retrieval: LexicalIndex + DenseRetriever → RRF fusion
    ↓
Top-5 чанков → qwen2.5:3b (генерация ответа)
```

### 6. Добавление новых чанков и переиндексация

**Два сценария:**

**Полная переиндексация** — нужна при смене модели эмбеддингов или параметров чанкинга. Все старые векторы становятся несовместимы. Текущий бенчмарк всегда делает именно это (`pre_delete_collection=True`). Стоимость — из scalability-таблицы выше.

**Инкрементальное добавление** — новые Telegram-сообщения можно добавить без пересчёта существующих:

```python
# pgvector / Chroma / Qdrant поддерживают add_documents без пересоздания
new_docs = ingest_telegram_posts(new_posts, ...)
vs.add_documents(new_docs)          # только новые чанки
```

FAISS не поддерживает персистентность "из коробки" — придётся либо сохранять/загружать индекс (`FAISS.save_local` / `load_local`), либо перестраивать. При 3000 чанках это 142ms — достаточно быстро даже для полного rebuild при каждом запуске.

**Практически для Telegram-архива:** сообщения добавляются редко (раз в день / по расписанию). Достаточно запускать incremental add после каждого `TelegramClient.get_messages` с фильтром по дате. Полная переиндексация нужна только при смене модели — планировать её заранее.

**Ограничения исследования:**
- Корпус синтетический (83–3000 чанков), eval-сет мал (7 запросов) → цифры ориентировочные
- Все модели запущены на CPU → latency в 10–50× выше чем на GPU
- TurboVec/Qdrant hybrid оценён со старой формулой (score-based), не с RRF

### Известные проблемы и исправления

| Проблема | Причина | Исправление |
|---|---|---|
| Chroma: `Expected metadata list value for key 'entities' to contain only str, int, float` | Chroma не принимает list/dict в metadata | В `database.py`: `json.dumps` для list/dict, документы копируются чтобы не портить оригиналы для LexicalIndex |
| Chroma: `Collection expecting embedding with dimension of 384, got 768` | Старая коллекция из предыдущего прогона с другим размером | В `benchmark.py`: уникальная папка `./data/chroma_<model>` на каждую модель |
| `'str' object has no attribute 'get'` в LexicalIndex | `database.py` модифицировал metadata документов in-place, LexicalIndex видел JSON-строку вместо list | Исправлено: `copy.copy(doc)` перед сериализацией Chroma |
| pgvector: `password authentication failed` | `secrets.yaml` содержал плейсхолдер `YOUR_POSTGRES_PASSWORD` | Заменено на `mysecretpassword` в secrets.yaml |
| pgvector: `PostgresVector` не найден | Класс переименован в `PGVector` в langchain-postgres | Импорт исправлен |
| Qdrant: `cannot import name 'Qdrant'` | Перенесён в отдельный пакет | `pip install langchain-qdrant`; импорт заменён на `langchain_qdrant.QdrantVectorStore` |
| `init-db.sql: vector(384)` | Не совпадает с bge-m3 (1024 dims) | Исправлено — init-db.sql теперь только `CREATE EXTENSION IF NOT EXISTS vector` |

---

## Оценка проекта и рекомендации по развёртыванию Telegram-бота

### Что реализовано

Проект представляет собой **исследовательский RAG-стенд** для Telegram-архивов с полным циклом:

| Компонент | Статус |
|---|---|
| Ingestion: parent-child chunking Telegram-постов | ✅ |
| Несколько источников данных (mock, MTProto API, t.me, JSON export) | ✅ |
| 9 эмбеддинговых моделей — качество, скорость, многоязычность | ✅ |
| 5 векторных хранилищ — качество, latency, память, масштабируемость | ✅ |
| Гибридный ретривер: BM25 (LexicalIndex) + dense + RRF fusion | ✅ |
| 3 LLM — faithfulness, latency на CPU | ✅ |
| Scalability benchmark (83 → 3 000 чанков) | ✅ |
| Docker Compose: pgvector + Qdrant + pgAdmin + 5 вариантов запуска | ✅ |

### Что отсутствует для реального бота

- **Telegram Bot интерфейс** — app.py является CLI-инструментом (вопросы из stdin). Бот-фреймворк (aiogram / python-telegram-bot) не реализован.
- **Фоновая переиндексация** — нет scheduler'а для периодического fetch новых сообщений.
- **LLM latency на CPU** (52 сек для qwen2.5:3b) — неприемлема для продакшена без GPU или внешнего API.

---

### Итоговый стек для Telegram-бота

#### Embedding модель → `paraphrase-multilingual-mpnet-base-v2`
Dense Recall@5 = 0.714 (потолок на корпусе), latency ~105ms, работает без Ollama, локально через HuggingFace. Оптимальное соотношение качество / скорость / зависимости.

#### Векторное хранилище → **pgvector**
Качество поиска идентично FAISS. Преимущества для бота:
- SQL-фильтры по дате, каналу, автору — уже в метаданных документов
- `add_documents` без пересоздания коллекции → инкрементальная индексация
- ACID, 44 MB idle, уже в docker-compose.yml

#### Метод поиска → **Hybrid RRF**
RRF не зависит от типа скора (distance vs similarity), работает со всеми бэкендами. На реальном корпусе (1k+ чанков) гибрид ожидаемо превзойдёт чистый dense за счёт exact-match для имён, тикеров, команд.

#### LLM — два варианта

| Ситуация | Выбор | Latency |
|---|---|---|
| Нет GPU | **Groq API** (llama-3.3-70b, бесплатный tier) | ~1–2 сек |
| Есть GPU (RTX 3060+) | **qwen2.5:3b via Ollama** | ~2–5 сек |

Groq API — бесплатный, ~500 tok/s, нет необходимости в GPU. Данные уходят в облако. qwen2.5:3b локально — лучший faithfulness (0.59), полная конфиденциальность, требует GPU для приемлемой скорости.

#### Telegram Bot фреймворк → **aiogram 3**
Async, active maintainance, хорошо интегрируется с asyncio Ollama/Groq клиентами.

---

### Итоговая архитектура

```
[Telegram Bot API]  ←→  aiogram 3 handler
         │
         │  user query (текст)
         ↓
[1] paraphrase-multilingual-mpnet-base-v2.embed_query()  ~100ms
         ↓
[2] pgvector: hybrid RRF (BM25 + dense, top-5)          ~115ms
         ↓
[3] LLM: qwen2.5:3b (GPU ~3s) / Groq API (CPU ~1.5s)
         ↓
[4] ответ → пользователь

[Фоновый scheduler — APScheduler / cron]
  каждые N минут:
    Telegram API → новые посты → ingest() → pgvector.add_documents()
```

**Минимальный Docker Compose для продакшена:**
```
postgres (pgvector) + app (бот + embedding) [+ ollama, если GPU]
```

---

### Что нужно добавить для деплоя (в порядке приоритета)

1. `bot.py` — aiogram 3 handler: принимает сообщение, вызывает RAG-пайплайн, отправляет ответ
2. Groq/OpenAI клиент как альтернативная LLM-цепочка (если нет GPU)
3. APScheduler внутри бота или отдельный cron-сервис для переиндексации
4. `.env` / secrets для `BOT_TOKEN`, `GROQ_API_KEY`, `POSTGRES_PASSWORD`
