import time
from config import load_config
from ingestion import ingest_telegram_posts
from database import get_embedding_model, init_vector_store
from retrieval import HybridRetriever, LexicalIndex, DenseRetriever, MetadataFilter, Reranker

# 1. Эмуляция выгрузки постов из Telegram
mock_telegram_posts = [
    {
        "channel_id": "1001",
        "channel_name": "telegram-research",
        "message_id": "5001",
        "date": "2026-06-01",
        "author": "admin",
        "reply_to_message_id": None,
        "forwarded_from": None,
        "media_type": None,
        "text": "Сегодня настроили Ollama локально на процессоре Intel i5. Использовали модель Qwen2.5-3B. Ответы генерируются со скоростью 12 токенов в секунду, оперативки съело около 2.5 гигабайт. Русский язык понимает отлично.",
    },
    {
        "channel_id": "1001",
        "channel_name": "telegram-research",
        "message_id": "5002",
        "date": "2026-06-03",
        "author": "researcher",
        "reply_to_message_id": "5001",
        "forwarded_from": None,
        "media_type": None,
        "text": "Важное напоминание про RAG-системы. Для коротких постов из мессенджеров размер чанка (chunk_size) лучше ставить небольшим — около 300-500 символов, иначе в один вектор замешается слишком много разных мыслей.",
    },
    {
        "channel_id": "1002",
        "channel_name": "ml-notes",
        "message_id": "6001",
        "date": "2026-06-04",
        "author": "analyst",
        "reply_to_message_id": None,
        "forwarded_from": None,
        "media_type": None,
        "text": "Сравниваем векторные базы данных. FAISS идеален для тестов «в памяти» на ноутбуке. Chroma хороша для простых локальных скриптов. Если нужен продакшн с мета-фильтрами, лучше сразу разворачивать pgvector в Docker.",
    },
]


def print_candidates(title: str, candidates):
    print(f"\n{title}")
    for idx, (doc, score) in enumerate(candidates, start=1):
        print(f"{idx}. message_id={doc.metadata.get('message_id')} chunk_id={doc.metadata.get('chunk_id')} parent_id={doc.metadata.get('parent_id')} score={score:.4f}")
        print(f"   channel={doc.metadata.get('channel_name')} date={doc.metadata.get('date')} author={doc.metadata.get('author')}")
        print(f"   text={doc.page_content[:160]}")


def build_evidence_context(candidates):
    pieces = []
    for doc, score in candidates:
        pieces.append(
            f"[{doc.metadata.get('channel_name')}|{doc.metadata.get('date')}|id={doc.metadata.get('message_id')}]: {doc.page_content}"
        )
    return "\n".join(pieces)


def main():
    config = load_config()
    print(f"Запущено исследовательский стенд: vector_store={config['vector_store']['type']}, llm={config['llm']['model_name']}")

    docs = ingest_telegram_posts(
        mock_telegram_posts,
        chunk_size=config["ingestion"]["chunk_size"],
        chunk_overlap=config["ingestion"]["chunk_overlap"],
    )

    filtered_docs = MetadataFilter(config).apply(docs)
    embeddings = get_embedding_model(config)
    vector_store = init_vector_store(config, filtered_docs, embeddings)

    lexical_index = LexicalIndex(filtered_docs)
    dense_retriever = DenseRetriever(vector_store)
    hybrid_retriever = HybridRetriever(
        lexical_index,
        dense_retriever,
        lambda_weight=config["retrieval"].get("fusion_weight", 0.5),
    )

    query = "Какие векторные базы подходят для продакшена и какую систему выбрать для Telegram-архива?"
    print(f"\n[Запрос пользователя]: {query}")

    lexical_candidates = lexical_index.search(query, top_k=config["retrieval"]["top_k_lexical"])
    dense_candidates = dense_retriever.search(query, top_k=config["retrieval"]["top_k_dense"])
    hybrid_candidates = hybrid_retriever.search(query, top_k=config["retrieval"]["top_k_hybrid"])

    print_candidates("Лексический поиск (топ-5):", lexical_candidates)
    print_candidates("Dense retrieval (топ-5):", dense_candidates)
    print_candidates("Гибридный поиск (топ-6):", hybrid_candidates)

    reranker = Reranker(config)
    reranked_candidates = reranker.rerank(query, hybrid_candidates, top_k=config["retrieval"]["top_k_rerank"])
    print_candidates("Reranker (топ-5):", reranked_candidates)

    evidence = build_evidence_context(reranked_candidates)
    system_prompt = (
        "Ты — ассистент для ответов по Telegram-архиву. Построй ответ строго на найденных сообщениях. "
        "Если данных недостаточно, честно скажи об этом и не придумывай. Учти идентификаторы сообщений."
    )
    human_prompt = f"Запрос: {query}\n\nНайденные доказательства:\n{evidence}"

    # Используем локальную модель Ollama только для формирования финального ответа.
    from langchain_ollama import ChatOllama
    llm = ChatOllama(model=config["llm"]["model_name"], temperature=config["llm"]["temperature"])

    print("\n[Генерация ответа]:")
    for chunk in llm.stream([("system", system_prompt), ("human", human_prompt)]):
        print(chunk.content, end="", flush=True)
    print()


if __name__ == "__main__":
    main()
