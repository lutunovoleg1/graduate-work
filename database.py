from langchain_huggingface import HuggingFaceEmbeddings
from langchain_ollama import OllamaEmbeddings
from langchain_community.vectorstores import FAISS
from langchain_chroma import Chroma
from langchain_postgres import PostgresVector
from langchain_core.documents import Document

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
        print(f"--- Инициализация ChromaDB (Локальная папка: {vs_cfg['persist_directory']}) ---")
        return Chroma.from_documents(
            documents=documents,
            embedding=embeddings,
            persist_directory=vs_cfg["persist_directory"]
        )
        
    elif vs_type == "pgvector":
        print("--- Инициализация PostgreSQL (pgvector) ---")
        pg_cfg = vs_cfg["postgres"]
        # Формируем строку подключения (Connection String)
        connection_string = f"postgresql+psycopg://{pg_cfg['user']}:{pg_cfg['password']}@{pg_cfg['host']}:{pg_cfg['port']}/{pg_cfg['dbname']}"
        
        # Создаем или подключаемся к таблице векторной базы
        return PostgresVector.from_documents(
            documents=documents,
            embedding=embeddings,
            connection=connection_string,
            collection_name=pg_cfg["collection_name"],
            use_jsonb=True # Хранит метаданные в гибком формате jsonb
        )
    else:
        raise ValueError(f"Неизвестный тип векторной базы: {vs_type}")
