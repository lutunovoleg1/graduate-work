from langchain_huggingface import HuggingFaceEmbeddings
from langchain_ollama import OllamaEmbeddings
from langchain_community.vectorstores import FAISS
from langchain_chroma import Chroma
from langchain_core.documents import Document

try:
    from langchain_postgres import PGVector
except ImportError:
    PGVector = None

try:
    from langchain_qdrant import QdrantVectorStore
except ImportError:
    QdrantVectorStore = None

try:
    from turbovec import TurboVec
except ImportError:
    TurboVec = None

def get_embedding_model(config):
    emb_cfg = config["embedding_model"]
    device = config["system"]["device"]
    
    if emb_cfg["provider"] == "huggingface":
        return HuggingFaceEmbeddings(
            model_name=emb_cfg["model_name"],
            model_kwargs={"device": device}
        )
    elif emb_cfg["provider"] == "ollama":
        return OllamaEmbeddings(model=emb_cfg["model_name"])
    else:
        raise ValueError(f"Неподдерживаемый провайдер эмбеддингов: {emb_cfg['provider']}")

def init_vector_store(config, documents, embeddings):
    vs_cfg = config["vector_store"]
    vs_type = vs_cfg["type"].lower()
    
    if vs_type == "faiss":
        print("--- Инициализация FAISS (In-Memory) ---")
        return FAISS.from_documents(documents, embeddings)
        
    elif vs_type == "chroma":
        import copy, json
        print(f"--- Инициализация ChromaDB (Локальная папка: {vs_cfg['persist_directory']}) ---")
        # Chroma принимает только str/int/float в metadata — копируем, чтобы не портить оригиналы
        chroma_docs = []
        for doc in documents:
            d = copy.copy(doc)
            d.metadata = {
                k: (json.dumps(v, ensure_ascii=False) if isinstance(v, (list, dict)) else v)
                for k, v in doc.metadata.items()
            }
            chroma_docs.append(d)
        return Chroma.from_documents(
            documents=chroma_docs,
            embedding=embeddings,
            persist_directory=vs_cfg["persist_directory"]
        )
        
    elif vs_type == "pgvector":
        if PGVector is None:
            raise ImportError("langchain_postgres не установлен.")
        print("--- Инициализация PostgreSQL (pgvector) ---")
        pg_cfg = vs_cfg["postgres"]
        connection_string = f"postgresql+psycopg://{pg_cfg['user']}:{pg_cfg['password']}@{pg_cfg['host']}:{pg_cfg['port']}/{pg_cfg['dbname']}"
        return PGVector.from_documents(
            documents=documents,
            embedding=embeddings,
            connection=connection_string,
            collection_name=pg_cfg["collection_name"],
            pre_delete_collection=True,
            use_jsonb=True,
        )
    elif vs_type == "qdrant":
        if QdrantVectorStore is None:
            raise ImportError("langchain_qdrant не установлен.")
        print("--- Инициализация Qdrant ---")
        q_cfg = vs_cfg["qdrant"]
        url = f"http://{q_cfg['host']}:{q_cfg['port']}"
        from qdrant_client import QdrantClient
        _client = QdrantClient(url=url)
        try:
            _client.delete_collection(q_cfg["collection_name"])
        except Exception:
            pass
        return QdrantVectorStore.from_documents(
            documents=documents,
            embedding=embeddings,
            collection_name=q_cfg["collection_name"],
            url=url,
            prefer_grpc=False,
        )
    elif vs_type == "turbovec":
        if TurboVec is None:
            raise ImportError(
                "Для TurboVec требуется установить пакет turbovec. Добавьте его в requirements.txt и соберите контейнер заново."
            )
        print("--- Инициализация TurboVec ---")
        return TurboVec.from_documents(documents=documents, embedding=embeddings)
    else:
        raise ValueError(f"Неизвестный тип векторной базы: {vs_type}")
