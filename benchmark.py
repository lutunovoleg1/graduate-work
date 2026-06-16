"""
Benchmark: embedding models × vector stores × retrieval methods.
Metrics: Recall@K, MRR, latency (ms).
"""
import gc
import subprocess
import sys
import time

from config import load_config
from ingestion import ingest_telegram_posts
from database import get_embedding_model, init_vector_store
from retrieval import HybridRetriever, LexicalIndex, DenseRetriever, MetadataFilter
from mock_posts import MOCK_POSTS

K = 5

# Ollama-модели: ollama pull <name>
# HuggingFace-модели: скачиваются автоматически
EMBEDDING_MATRIX = [
    {"provider": "huggingface", "model_name": "sentence-transformers/all-MiniLM-L6-v2"},
    {"provider": "huggingface", "model_name": "sentence-transformers/paraphrase-multilingual-mpnet-base-v2"},
    {"provider": "huggingface", "model_name": "sberbank-ai/sbert_large_nlu_ru"},
    {"provider": "ollama", "model_name": "bge-m3"},
    {"provider": "ollama", "model_name": "bge-large"},
    {"provider": "ollama", "model_name": "mxbai-embed-large"},
    {"provider": "ollama", "model_name": "nomic-embed-text"},
    {"provider": "ollama", "model_name": "paraphrase-multilingual"},
    {"provider": "ollama", "model_name": "snowflake-arctic-embed2"},
]

# faiss и chroma — локальные, без Docker
# pgvector — нужен: docker-compose up -d postgres
# qdrant   — нужен: docker-compose up -d qdrant
VECTORSTORE_MATRIX = [ "turbovec", "qdrant", "pgvector", "faiss", "chroma"]

EVAL_SET = [
    ("Какие векторные базы подходят для продакшена?",
     {"6001", "6003", "6014", "6039"}),
    ("Как работает гибридный поиск и RRF?",
     {"5003", "5013"}),
    ("Как запустить Ollama локально на CPU?",
     {"5001", "6009"}),
    ("Какие метрики оценивают качество retrieval?",
     {"5006", "5020", "5042"}),
    ("В чём преимущество bge-m3 для русского языка?",
     {"6002", "6006", "6037"}),
    ("Как выбрать размер чанка при индексировании?",
     {"5002", "5015", "5022"}),
    ("Сравни pgvector и Qdrant для Telegram-архива",
     {"6003", "6014", "6030", "6039"}),
]


def ensure_docker(vs_types):
    needed = []
    if "pgvector" in vs_types:
        needed.append("postgres")
    if "qdrant" in vs_types:
        needed.append("qdrant")
    if not needed:
        return
    print(f"\nЗапускаем Docker: {' '.join(needed)} ...")
    r = subprocess.run(
        ["docker-compose", "up", "-d"] + needed,
        capture_output=True, text=True,
    )
    if r.returncode != 0:
        print(f"  Docker недоступен — pgvector/qdrant будут пропущены\n  {r.stderr.strip()[:120]}")
        return
    print("  Ждём готовности сервисов (10s)...")
    time.sleep(10)


def recall_at_k(results, relevant):
    ids = {str(doc.metadata.get("message_id")) for doc, _ in results[:K]}
    return len(ids & relevant) / len(relevant)


def mrr_score(results, relevant):
    for rank, (doc, _) in enumerate(results, 1):
        if str(doc.metadata.get("message_id")) in relevant:
            return 1.0 / rank
    return 0.0


def evaluate(fn, queries):
    recalls, mrrs, latencies = [], [], []
    for query, relevant in queries:
        t0 = time.perf_counter()
        hits = fn(query)
        latencies.append((time.perf_counter() - t0) * 1000)
        recalls.append(recall_at_k(hits, relevant))
        mrrs.append(mrr_score(hits, relevant))
    return (
        sum(recalls) / len(recalls),
        sum(mrrs) / len(mrrs),
        sum(latencies) / len(latencies),
    )


def run_one(config, vs_type, emb_cfg):
    config["vector_store"]["type"] = vs_type
    config["embedding_model"] = emb_cfg

    if vs_type == "chroma":
        import shutil
        safe = emb_cfg["model_name"].replace("/", "_").replace(":", "_")
        persist_dir = f"./data/chroma_{safe}"
        shutil.rmtree(persist_dir, ignore_errors=True)
        config["vector_store"]["persist_directory"] = persist_dir

    docs = ingest_telegram_posts(
        MOCK_POSTS,
        chunk_size=config["ingestion"]["chunk_size"],
        chunk_overlap=config["ingestion"]["chunk_overlap"],
    )
    filtered = MetadataFilter(config).apply(docs)
    embeddings = get_embedding_model(config)
    vs = init_vector_store(config, filtered, embeddings)

    lexical = LexicalIndex(filtered)
    dense = DenseRetriever(vs)
    hybrid = HybridRetriever(
        lexical, dense,
        lambda_weight=config["retrieval"].get("fusion_weight", 0.5),
    )

    label = f"{vs_type:<10} | {emb_cfg['model_name']}"
    print(f"\n=== {label} ===")
    print(f"  {'метод':<10} {'Recall@'+str(K):<12} {'MRR':<10} {'ms'}")
    print(f"  {'-'*38}")

    result = {"vs": vs_type, "model": emb_cfg["model_name"]}
    for name, fn in [
        ("lexical", lambda q: lexical.search(q, top_k=K)),
        ("dense",   lambda q: dense.search(q, top_k=K)),
        ("hybrid",  lambda q: hybrid.search(q, top_k=K)),
    ]:
        r, m, lat = evaluate(fn, EVAL_SET)
        print(f"  {name:<10} {r:.3f}{'':8} {m:.3f}{'':6} {lat:.1f}")
        result[f"{name}_recall"] = r
        result[f"{name}_mrr"] = m
    return result


if __name__ == "__main__":
    if sys.stdout.encoding.lower() != "utf-8":
        sys.stdout.reconfigure(encoding="utf-8")

    config = load_config()
    ensure_docker(VECTORSTORE_MATRIX)
    print(f"Запросов: {len(EVAL_SET)} | K={K}")
    print(f"Комбинаций: {len(VECTORSTORE_MATRIX)} × {len(EMBEDDING_MATRIX)} = {len(VECTORSTORE_MATRIX)*len(EMBEDDING_MATRIX)}")

    summary = []
    for vs_type in VECTORSTORE_MATRIX:
        for emb_cfg in EMBEDDING_MATRIX:
            try:
                row = run_one(config, vs_type, emb_cfg)
                summary.append(row)
            except Exception as e:
                hint = f"ollama pull {emb_cfg['model_name']}" if "not found" in str(e) else str(e)[:80]
                print(f"\n  [пропущено] {vs_type} | {emb_cfg['model_name']}: {hint}")
            finally:
                gc.collect()

    if summary:
        print("\n" + "=" * 72)
        print(f"СВОДКА: hybrid Recall@{K} по всем комбинациям (топ по убыванию)")
        print(f"  {'Хранилище':<12} {'Embedding':<44} {'R@5':<8} {'MRR'}")
        print(f"  {'-'*68}")
        for row in sorted(summary, key=lambda r: r["hybrid_recall"], reverse=True):
            print(f"  {row['vs']:<12} {row['model']:<44} {row['hybrid_recall']:.3f}{'':4} {row['hybrid_mrr']:.3f}")
