"""
LLM benchmark для RAG-стенда.
Метрики: latency (ms), tokens/sec, faithfulness (доля терминов из контекста в ответе).
"""
import sys, time
import requests

from config import load_config
from ingestion import ingest_telegram_posts
from mock_posts import MOCK_POSTS
from retrieval import MetadataFilter, LexicalIndex, DenseRetriever, HybridRetriever
from database import get_embedding_model, init_vector_store

MODELS = ["qwen2.5:3b", "llama3.2:3b", "gemma3:1b"]

EVAL_SET = [
    ("Как работает гибридный поиск и RRF?",
     ["rrf", "ранжирован", "лексическ", "dense", "гибридн", "reciprocal"]),
    ("В чём преимущество bge-m3 для русского языка?",
     ["bge", "русск", "многоязычн", "эмбеддинг", "точност"]),
    ("Как выбрать размер чанка при индексировании?",
     ["чанк", "размер", "overlap", "перекрыт", "токен", "длин"]),
]

PROMPT_TEMPLATE = """Ты — ассистент для поиска по Telegram-архиву. Отвечай кратко и по делу, только на основе контекста.

Контекст:
{context}

Вопрос: {query}

Ответ:"""


def ollama_generate(model: str, prompt: str):
    t0 = time.perf_counter()
    try:
        r = requests.post(
            "http://localhost:11434/api/generate",
            json={"model": model, "prompt": prompt, "stream": False},
            timeout=120,
        )
        r.raise_for_status()
        data = r.json()
    except Exception as e:
        return None, None, str(e)[:60]

    elapsed_ms = (time.perf_counter() - t0) * 1000
    text = data.get("response", "")
    eval_count = data.get("eval_count", 0)
    eval_duration_ns = data.get("eval_duration", 1)
    tok_per_sec = eval_count / (eval_duration_ns / 1e9) if eval_duration_ns else 0
    return elapsed_ms, tok_per_sec, text


def faithfulness(answer: str, keywords: list) -> float:
    ans = answer.lower()
    hits = sum(1 for kw in keywords if kw.lower() in ans)
    return hits / len(keywords) if keywords else 0.0


if __name__ == "__main__":
    if sys.stdout.encoding.lower() != "utf-8":
        sys.stdout.reconfigure(encoding="utf-8")

    # Готовим retriever (FAISS + лучшая модель)
    config = load_config()
    config["embedding_model"] = {
        "provider": "huggingface",
        "model_name": "sentence-transformers/paraphrase-multilingual-mpnet-base-v2",
    }
    config["vector_store"]["type"] = "faiss"

    docs = MetadataFilter(config).apply(
        ingest_telegram_posts(MOCK_POSTS,
                              chunk_size=config["ingestion"]["chunk_size"],
                              chunk_overlap=config["ingestion"]["chunk_overlap"])
    )
    embeddings = get_embedding_model(config)
    vs = init_vector_store(config, docs, embeddings)
    lexical = LexicalIndex(docs)
    dense = DenseRetriever(vs)
    hybrid = HybridRetriever(lexical, dense, lambda_weight=0.5)

    print(f"\n{'='*72}")
    print(f"LLM BENCHMARK  |  retriever: hybrid FAISS + paraphrase-multilingual")
    print(f"{'='*72}")
    print(f"  {'Модель':<20} {'Latency':>10} {'tok/s':>8} {'Faith':>8}  Ответ (первые 120 симв.)")
    print(f"  {'-'*70}")

    results = []
    for query, keywords in EVAL_SET:
        hits = hybrid.search(query, top_k=5)
        context = "\n---\n".join(doc.page_content[:300] for doc, _ in hits)
        prompt = PROMPT_TEMPLATE.format(context=context, query=query)

        print(f"\n  Запрос: {query}")
        for model in MODELS:
            lat_ms, tok_s, answer = ollama_generate(model, prompt)
            if lat_ms is None:
                print(f"  {model:<20} {'ОШИБКА':>10}  {answer}")
                continue
            faith = faithfulness(answer, keywords)
            preview = answer.replace("\n", " ")[:120]
            print(f"  {model:<20} {lat_ms:>8.0f}ms {tok_s:>7.1f} {faith:>7.2f}  {preview}")
            results.append({"model": model, "query": query,
                            "lat_ms": lat_ms, "tok_s": tok_s, "faith": faith})

    # Сводка
    from collections import defaultdict
    agg = defaultdict(lambda: {"lat": [], "tok": [], "faith": []})
    for r in results:
        agg[r["model"]]["lat"].append(r["lat_ms"])
        agg[r["model"]]["tok"].append(r["tok_s"])
        agg[r["model"]]["faith"].append(r["faith"])

    print(f"\n{'='*72}")
    print(f"СВОДКА (среднее по {len(EVAL_SET)} запросам)")
    print(f"  {'Модель':<20} {'Latency avg':>12} {'tok/s avg':>10} {'Faithfulness':>14}")
    print(f"  {'-'*60}")
    for model, v in agg.items():
        avg_lat = sum(v["lat"]) / len(v["lat"])
        avg_tok = sum(v["tok"]) / len(v["tok"])
        avg_faith = sum(v["faith"]) / len(v["faith"])
        print(f"  {model:<20} {avg_lat:>10.0f}ms {avg_tok:>9.1f} {avg_faith:>13.2f}")
