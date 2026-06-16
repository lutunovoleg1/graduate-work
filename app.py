import argparse
import sys
from typing import Any, Optional
from config import load_config
from ingestion import ingest_telegram_posts, fetch_telegram_channel_posts, fetch_telegram_tme_posts, ingest_telegram_export
from database import get_embedding_model, init_vector_store
from retrieval import HybridRetriever, LexicalIndex, DenseRetriever, MetadataFilter, Reranker
from mock_posts import MOCK_POSTS


def _preview_text(text: str, length: int = 220) -> str:
    if len(text) <= length:
        return text
    truncated = text[:length].rsplit(" ", 1)[0]
    return truncated + "..."


def print_candidates(title: str, candidates):
    print(f"\n{title}")
    for idx, (doc, score) in enumerate(candidates, start=1):
        print(f"{idx}. message_id={doc.metadata.get('message_id')} chunk_id={doc.metadata.get('chunk_id')} parent_id={doc.metadata.get('parent_id')} score={score:.4f}")
        print(f"   channel={doc.metadata.get('channel_name')} date={doc.metadata.get('date')} author={doc.metadata.get('author')}")
        print(f"   text={_preview_text(doc.page_content)}")


def build_evidence_context(candidates, max_chunk_chars: int = 180, max_docs: int = 3):
    pieces = []
    for doc, score in candidates[:max_docs]:
        text = _preview_text(doc.page_content, length=max_chunk_chars)
        pieces.append(
            f"[{doc.metadata.get('channel_name')}|{doc.metadata.get('date')}|id={doc.metadata.get('message_id')}]: {text}"
        )
    return "\n".join(pieces)


def _truncate_text(text: str, max_chars: int = 1400) -> str:
    if len(text) <= max_chars:
        return text
    truncated = text[:max_chars]
    if "\n" in truncated:
        truncated = truncated.rsplit("\n", 1)[0]
    return truncated + "\n... (truncated evidence due to model limit)"


class HFTextGenModel:
    def __init__(self, pipe, max_new_tokens: int = 256):
        self.pipe = pipe
        self.max_new_tokens = max_new_tokens

    def invoke(self, prompt: str) -> str:
        result = self.pipe(
            prompt,
            max_new_tokens=self.max_new_tokens,
            return_full_text=False,
            truncation=True,
        )
        if result and isinstance(result, list) and "generated_text" in result[0]:
            return result[0]["generated_text"]
        return str(result)

    def stream(self, prompt: str):
        text = self.invoke(prompt)
        yield text

    def generate(self, prompts):
        prompt = prompts[0] if isinstance(prompts, list) else prompts
        text = self.invoke(prompt)
        return text


def parse_args():
    parser = argparse.ArgumentParser(description="Telegram RAG research stand")
    parser.add_argument(
        "--source",
        choices=["mock", "channel", "tme", "export"],
        default="mock",
        help="Источник данных: mock, channel (MTProto), tme (публичная страница) или export (JSON export Telegram Desktop)",
    )
    parser.add_argument("--channel", help="Имя Telegram-канала без t.me/ (например moving_to_ds)")
    parser.add_argument("--limit", type=int, help="Количество сообщений для загрузки из канала")
    parser.add_argument("--file", help="Путь к JSON-экспорту Telegram Desktop, если используется source=export")
    parser.add_argument("--vector-store", choices=["faiss", "chroma", "pgvector", "qdrant", "turbovec"], help="Выбор векторной базы при запуске")
    return parser.parse_args()


def load_documents(config, source: str, channel_override: Optional[str] = None, limit_override: Optional[int] = None, file_path: Optional[str] = None):
    if source == "channel":
        telegram_config = config.get("telegram", {})
        api_id = telegram_config.get("api_id")
        api_hash = telegram_config.get("api_hash")
        channel_username = channel_override or telegram_config.get("channel_username")
        limit = limit_override or telegram_config.get("limit", 200)

        if api_id is None or api_hash is None:
            raise ValueError(
                "Telegram API credentials не заданы. Укажите telegram.api_id и telegram.api_hash в config.yaml."
            )
        if not channel_username:
            raise ValueError(
                "Не указан Telegram-канал. Передайте --channel или задайте telegram.channel_username в config.yaml."
            )

        print(f"Загружаем сообщения из Telegram-канала: {channel_username} (limit={limit})")
        raw_posts = fetch_telegram_channel_posts(api_id, api_hash, channel_username, limit=limit, session_name=telegram_config.get("session_name", "telegram_session"))
        return ingest_telegram_posts(raw_posts, chunk_size=config["ingestion"]["chunk_size"], chunk_overlap=config["ingestion"]["chunk_overlap"])

    if source == "tme":
        channel_username = channel_override or config.get("telegram", {}).get("channel_username")
        limit = limit_override or config.get("telegram", {}).get("limit", 200)
        if not channel_username:
            raise ValueError(
                "Не указан Telegram-канал. Передайте --channel или задайте telegram.channel_username в config.yaml."
            )
        print(f"Загружаем публичные сообщения с t.me: {channel_username} (limit={limit})")
        raw_posts = fetch_telegram_tme_posts(channel_username, limit=limit)
        return ingest_telegram_posts(raw_posts, chunk_size=config["ingestion"]["chunk_size"], chunk_overlap=config["ingestion"]["chunk_overlap"])

    if source == "export":
        path = file_path
        if not path:
            raise ValueError("Для source=export необходимо указать --file путь к JSON-экспорту Telegram Desktop.")
        print(f"Загружаем сообщения из экспортированного файла: {path}")
        return ingest_telegram_export(path, chunk_size=config["ingestion"]["chunk_size"], chunk_overlap=config["ingestion"]["chunk_overlap"])

    return ingest_telegram_posts(
        MOCK_POSTS,
        chunk_size=config["ingestion"]["chunk_size"],
        chunk_overlap=config["ingestion"]["chunk_overlap"],
    )


def get_chat_model(config: dict[str, Any]):
    llm_cfg = config.get("llm", {})
    provider = llm_cfg.get("provider", "ollama").lower()
    model_name = llm_cfg.get("model_name")
    temperature = llm_cfg.get("temperature", 0.1)

    if provider == "ollama":
        try:
            from langchain_ollama import ChatOllama  # type: ignore[import]
        except ImportError as exc:
            raise ImportError(
                "Не найден пакет langchain_ollama. Установите его: pip install langchain-ollama"
            ) from exc
        return ChatOllama(model=model_name, temperature=temperature)

    if provider == "huggingface":
        try:
            from transformers import AutoModelForCausalLM, AutoTokenizer, pipeline
        except ImportError as exc:
            raise ImportError(
                "Пакет transformers не установлен. Установите его: pip install transformers"
            ) from exc

        if model_name is None:
            raise ValueError("llm.model_name должен быть задан для provider=\"huggingface\".")

        if model_name.startswith("http://") or model_name.startswith("https://"):
            try:
                from langchain_huggingface.llms.huggingface_endpoint import HuggingFaceEndpoint
            except ImportError as exc:
                raise ImportError(
                    "Пакет langchain-huggingface не установлен для HF endpoint. "
                    "Установите его: pip install langchain-huggingface"
                ) from exc
            return HuggingFaceEndpoint(
                endpoint_url=model_name,
                task="text-generation",
                max_new_tokens=llm_cfg.get("max_new_tokens", 512),
                temperature=temperature,
                streaming=True,
            )

        device = config.get("system", {}).get("device", "cpu")
        device_value = -1 if str(device).lower() == "cpu" else 0

        tokenizer = AutoTokenizer.from_pretrained(model_name)
        if tokenizer.pad_token is None:
            tokenizer.pad_token = tokenizer.eos_token

        model = AutoModelForCausalLM.from_pretrained(model_name)
        pipe = pipeline(
            "text-generation",
            model=model,
            tokenizer=tokenizer,
            device=device_value,
            return_full_text=False,
        )
        return HFTextGenModel(pipe, max_new_tokens=llm_cfg.get("max_new_tokens", 256))

    raise ValueError(f"Неподдерживаемый llm.provider: {provider}")


def main():
    if sys.stdout.encoding.lower() != 'utf-8':
        sys.stdout.reconfigure(encoding='utf-8')
    if sys.stderr.encoding.lower() != 'utf-8':
        sys.stderr.reconfigure(encoding='utf-8')

    args = parse_args()
    config = load_config()
    print(f"Запущено исследовательский стенд: vector_store={config['vector_store']['type']}, llm={config['llm']['model_name']}")

    docs = load_documents(config, args.source, channel_override=args.channel, limit_override=args.limit, file_path=args.file)
    filtered_docs = MetadataFilter(config).apply(docs)
    embeddings = get_embedding_model(config)
    if args.vector_store:
        config["vector_store"]["type"] = args.vector_store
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

    llm = get_chat_model(config)
    reranker = Reranker(llm)
    reranked_candidates = reranker.rerank(query, hybrid_candidates, top_k=config["retrieval"]["top_k_rerank"])
    print_candidates("Reranker (топ-5):", reranked_candidates)

    evidence = build_evidence_context(reranked_candidates)
    evidence = _truncate_text(evidence, max_chars=2500)
    system_prompt = (
        "Ты — ассистент для ответов по Telegram-архиву. Построй ответ строго на найденных сообщениях. "
        "Если данных недостаточно, честно скажи об этом и не придумывай. Учти идентификаторы сообщений."
    )
    human_prompt = f"Запрос: {query}\n\nНайденные доказательства:\n{evidence}"
    prompt_text = f"{system_prompt}\n\n{human_prompt}"

    print("\n[Генерация ответа]:")
    try:
        for chunk in llm.stream(prompt_text):
            if hasattr(chunk, "content"):
                print(chunk.content, end="", flush=True)
            else:
                print(chunk, end="", flush=True)
        print()
    except Exception as exc:
        print(f"Warning: LLM generation failed: {exc}")
        print("\n[LLM недоступен] Показываю найденные доказательства:\n")
        print(evidence)


if __name__ == "__main__":
    main()
