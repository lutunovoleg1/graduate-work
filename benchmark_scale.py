"""
Scalability benchmark: latency и память при росте корпуса.
Эмбеддинги вычисляются ОДИН РАЗ на каждый размер корпуса, потом переиспользуются.
"""
import copy, gc, json, shutil, subprocess, sys, time

import numpy as np
import psutil

from config import load_config
from ingestion import ingest_telegram_posts
from mock_posts import MOCK_POSTS
from retrieval import MetadataFilter, DenseRetriever
from database import get_embedding_model, init_vector_store
from langchain_core.documents import Document
from langchain_core.embeddings import Embeddings

CORPUS_SIZES = [83, 500, 1000, 3000]
QUERY = "Какие векторные базы подходят для продакшена?"
EMB_CFG = {"provider": "huggingface", "model_name": "sentence-transformers/paraphrase-multilingual-mpnet-base-v2"}
STORES = ["turbovec", "faiss", "chroma", "pgvector", "qdrant"]


class CachedEmbeddings(Embeddings):
    """Обёртка: embed_documents возвращает кэш, embed_query — реальный вызов модели."""
    def __init__(self, real_embedder, docs):
        texts = [d.page_content for d in docs]
        vecs = real_embedder.embed_documents(texts)
        self._cache = dict(zip(texts, vecs))
        self._real = real_embedder

    def embed_documents(self, texts):
        missing = [t for t in texts if t not in self._cache]
        if missing:
            new_vecs = self._real.embed_documents(missing)
            self._cache.update(zip(missing, new_vecs))
        return [self._cache[t] for t in texts]

    def embed_query(self, text):
        return self._real.embed_query(text)

    def __call__(self, text):
        return self.embed_query(text)


def expand_corpus(base_docs, target_size):
    docs, i = [], 0
    while len(docs) < target_size:
        for doc in base_docs:
            if len(docs) >= target_size:
                break
            d = copy.copy(doc)
            d.metadata = dict(doc.metadata)
            d.metadata["chunk_id"] = f"{doc.metadata.get('chunk_id', 'x')}_{i}"
            docs.append(d)
        i += 1
    return docs


def ensure_docker():
    print("Запускаем Docker: postgres qdrant ...")
    r = subprocess.run(["docker-compose", "up", "-d", "postgres", "qdrant"],
                       capture_output=True, text=True)
    if r.returncode != 0:
        print(f"  Docker недоступен: {r.stderr.strip()[:80]}")
    else:
        time.sleep(10)


def measure_one(config, vs_type, docs, cached_emb):
    proc = psutil.Process()
    mem_before = proc.memory_info().rss / 1024**2

    if vs_type == "chroma":
        safe = f"scale_{len(docs)}"
        shutil.rmtree(f"./data/chroma_{safe}", ignore_errors=True)
        config["vector_store"]["persist_directory"] = f"./data/chroma_{safe}"

    # для Chroma нужна сериализация metadata
    if vs_type == "chroma":
        store_docs = []
        for doc in docs:
            d = copy.copy(doc)
            d.metadata = {k: (json.dumps(v, ensure_ascii=False) if isinstance(v, (list, dict)) else v)
                          for k, v in doc.metadata.items()}
            store_docs.append(d)
    else:
        store_docs = docs

    t_idx = time.perf_counter()
    try:
        vs = init_vector_store(config, store_docs, cached_emb)
    except Exception as e:
        return None, None, None, str(e)[:70]
    idx_ms = (time.perf_counter() - t_idx) * 1000

    mem_after = proc.memory_info().rss / 1024**2

    retriever = DenseRetriever(vs)
    lats = []
    for _ in range(5):
        t0 = time.perf_counter()
        retriever.search(QUERY, top_k=5)
        lats.append((time.perf_counter() - t0) * 1000)

    del vs
    gc.collect()
    return idx_ms, float(np.mean(lats)), mem_after - mem_before, None


if __name__ == "__main__":
    if sys.stdout.encoding.lower() != "utf-8":
        sys.stdout.reconfigure(encoding="utf-8")

    ensure_docker()

    config = load_config()
    config["embedding_model"] = EMB_CFG

    base_docs = MetadataFilter(config).apply(
        ingest_telegram_posts(MOCK_POSTS,
                              chunk_size=config["ingestion"]["chunk_size"],
                              chunk_overlap=config["ingestion"]["chunk_overlap"])
    )
    print(f"Базовый корпус: {len(base_docs)} чанков")
    real_emb = get_embedding_model(config)

    results = {}

    for n in CORPUS_SIZES:
        docs = expand_corpus(base_docs, n)
        print(f"\nВычисляем эмбеддинги для {n} чанков...")
        cached_emb = CachedEmbeddings(real_emb, docs)

        print(f"\n{'='*62}")
        print(f"Корпус: {n} чанков")
        print(f"  {'Хранилище':<12} {'Индексация':>13} {'Запрос':>10} {'Память':>10}")
        print(f"  {'-'*48}")

        for vs_type in STORES:
            config["vector_store"]["type"] = vs_type
            idx_ms, q_ms, mem_mb, err = measure_one(config, vs_type, docs, cached_emb)
            if err:
                print(f"  {vs_type:<12} {'пропущено':>13}  {err}")
            else:
                print(f"  {vs_type:<12} {idx_ms:>11.0f}ms {q_ms:>8.1f}ms {mem_mb:>8.0f}MB")
                results[(vs_type, n)] = (idx_ms, q_ms, mem_mb)
            gc.collect()

    print(f"\n{'='*62}")
    print("СВОДКА: query latency (ms) по размерам корпуса")
    header = f"  {'Хранилище':<12}" + "".join(f"{n:>8}" for n in CORPUS_SIZES)
    print(header)
    print(f"  {'-'*58}")
    for vs in STORES:
        row = f"  {vs:<12}"
        for n in CORPUS_SIZES:
            val = results.get((vs, n))
            row += f" {val[1]:>6.1f}ms" if val else f" {'—':>8}"
        print(row)

    print(f"\nСВОДКА: время индексации (ms)")
    print(header)
    print(f"  {'-'*58}")
    for vs in STORES:
        row = f"  {vs:<12}"
        for n in CORPUS_SIZES:
            val = results.get((vs, n))
            row += f" {val[0]:>6.0f}ms" if val else f" {'—':>8}"
        print(row)
