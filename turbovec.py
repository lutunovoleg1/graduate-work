"""
TurboVec — минимальный in-memory векторный индекс на numpy (brute-force cosine).
Интерфейс совместим с FAISS/Chroma: from_documents + similarity_search_with_score.
"""
import numpy as np
from typing import List, Tuple
from langchain_core.documents import Document


class TurboVec:
    def __init__(self, docs: List[Document], vecs: np.ndarray, embedding):
        self.docs = docs
        self.vecs = vecs  # (n, dim), L2-нормализованные
        self._embedding = embedding

    @classmethod
    def from_documents(cls, documents: List[Document], embedding, **kwargs) -> "TurboVec":
        texts = [d.page_content for d in documents]
        vecs = np.array(embedding.embed_documents(texts), dtype=np.float32)
        norms = np.linalg.norm(vecs, axis=1, keepdims=True)
        norms[norms == 0] = 1.0
        vecs /= norms
        return cls(documents, vecs, embedding)

    def similarity_search_with_score(self, query: str, k: int = 5) -> List[Tuple[Document, float]]:
        qvec = np.array(self._embedding.embed_query(query), dtype=np.float32)
        qnorm = np.linalg.norm(qvec)
        if qnorm > 0:
            qvec /= qnorm
        scores = self.vecs @ qvec
        top_idx = np.argsort(scores)[::-1][:k]
        # возвращаем cosine distance (1 - similarity) чтобы совпадать с FAISS: меньше = лучше
        return [(self.docs[i], float(1.0 - scores[i])) for i in top_idx]
