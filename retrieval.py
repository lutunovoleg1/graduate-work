from typing import Any, Dict, Iterable, List, Optional, Tuple
from langchain_core.documents import Document


class LexicalIndex:
    def __init__(self, documents: List[Document]):
        self.documents = documents

    def search(self, query: str, top_k: int = 5) -> List[Tuple[Document, float]]:
        tokens = [t for t in query.lower().split() if len(t) > 2]
        scores: List[Tuple[Document, float]] = []

        for doc in self.documents:
            text = doc.page_content.lower()
            score = 0.0
            for token in tokens:
                if token in text:
                    score += 1.0
            for entity in doc.metadata.get("entities", []):
                entity_text = entity.get("text", "").lower()
                for token in tokens:
                    if token in entity_text:
                        score += 0.5
            channel = str(doc.metadata.get("channel_name", "")).lower()
            author = str(doc.metadata.get("author", "")).lower()
            for token in tokens:
                if token in channel:
                    score += 0.3
                if token in author:
                    score += 0.3
            if score > 0:
                scores.append((doc, score))

        scores.sort(key=lambda item: item[1], reverse=True)
        return scores[:top_k]


class MetadataFilter:
    def __init__(self, config: Dict):
        self.filter_config = config.get("retrieval", {}).get("metadata_filter", {})

    def apply(self, documents: Iterable[Document]) -> List[Document]:
        results = []
        for doc in documents:
            if self._matches(doc):
                results.append(doc)
        return results

    def _matches(self, doc: Document) -> bool:
        cfg = self.filter_config
        if not cfg:
            return True
        channel_name = cfg.get("channel_name")
        author = cfg.get("author")
        date_from = cfg.get("date_from")
        date_to = cfg.get("date_to")
        has_media = cfg.get("has_media")

        if channel_name and channel_name.lower() not in str(doc.metadata.get("channel_name", "")).lower():
            return False
        if author and author.lower() not in str(doc.metadata.get("author", "")).lower():
            return False

        date = doc.metadata.get("date")
        if date and date_from and date < date_from:
            return False
        if date and date_to and date > date_to:
            return False
        if has_media is not None:
            if bool(doc.metadata.get("media_type")) != bool(has_media):
                return False

        return True


class DenseRetriever:
    def __init__(self, vector_store):
        self.vector_store = vector_store

    def search(self, query: str, top_k: int = 5) -> List[Tuple[Document, float]]:
        matches = self.vector_store.similarity_search_with_score(query, k=top_k)
        return [(doc, float(score)) for doc, score in matches]


class HybridRetriever:
    def __init__(self, lexical_index: LexicalIndex, dense_retriever: DenseRetriever, lambda_weight: float = 0.5):
        self.lexical_index = lexical_index
        self.dense_retriever = dense_retriever
        self.lambda_weight = lambda_weight

    def search(self, query: str, top_k: int = 6) -> List[Tuple[Document, float]]:
        lexical = self.lexical_index.search(query, top_k=top_k * 2)
        dense = self.dense_retriever.search(query, top_k=top_k * 2)

        scores: Dict[str, float] = {}
        docs: Dict[str, Document] = {}

        # RRF: score = 1/(K+rank) — не зависит от направления скора (дистанция vs similarity)
        K_RRF = 60
        for rank, (doc, _) in enumerate(lexical, 1):
            doc_id = self._get_doc_id(doc)
            scores[doc_id] = scores.get(doc_id, 0.0) + 1.0 / (K_RRF + rank)
            docs[doc_id] = doc

        for rank, (doc, _) in enumerate(dense, 1):
            doc_id = self._get_doc_id(doc)
            scores[doc_id] = scores.get(doc_id, 0.0) + 1.0 / (K_RRF + rank)
            docs[doc_id] = doc

        ranked = sorted(scores.items(), key=lambda item: item[1], reverse=True)
        return [(docs[doc_id], score) for doc_id, score in ranked[:top_k]]

    @staticmethod
    def _get_doc_id(doc: Document) -> str:
        return str(doc.metadata.get("chunk_id") or doc.metadata.get("message_id") or hash(doc.page_content))


class Reranker:
    def __init__(self, llm: Any):
        self.llm = llm

    def rerank(self, query: str, candidates: List[Tuple[Document, float]], top_k: int = 5) -> List[Tuple[Document, float]]:
        if not candidates:
            return []

        prompt_parts = [
            "Ты — reranker для русскоязычного стенда Telegram retrieval. Перранжируй кандидатов по релевантности запросу.",
            "Если информация недостаточно связана с запросом, снизь документ в списке.",
            "Выведи результат в формате: индекс — оценка — message_id — фрагмент текста."
        ]

        docs_text = []
        for idx, (doc, score) in enumerate(candidates[:3], start=1):
            preview = doc.page_content.replace("\n", " ")[:180]
            docs_text.append(
                f"Документ {idx}: id={doc.metadata.get('message_id')} parent={doc.metadata.get('parent_id')} score={score:.3f}\n{preview}\n"
            )

        system_prompt = "\n".join(prompt_parts)
        human_prompt = f"Запрос: {query}\n\nКандидаты:\n{''.join(docs_text)}"
        prompt_text = f"{system_prompt}\n\n{human_prompt}"

        try:
            if hasattr(self.llm, "invoke"):
                response = self.llm.invoke(prompt_text)
            else:
                response = self.llm.generate([prompt_text])
            response_text = self._extract_text(response)
        except Exception as exc:
            # Если внешний LLM недоступен — делаем безопасный fallback
            print(f"Warning: reranker LLM error, falling back to score-only ordering: {exc}")
            return sorted(candidates, key=lambda pair: pair[1], reverse=True)[:top_k]
        ranked_ids = self._parse_reranker_response(response_text)

        id_map = {self._get_doc_id(doc): (doc, score) for doc, score in candidates}
        reordered: List[Tuple[Document, float]] = []
        for doc_id in ranked_ids:
            if doc_id in id_map:
                reordered.append(id_map[doc_id])
        for doc_id, pair in id_map.items():
            if doc_id not in ranked_ids:
                reordered.append(pair)

        return reordered[:top_k]

    @staticmethod
    def _extract_text(response: Any) -> str:
        if hasattr(response, "generations"):
            first = response.generations[0][0]
            return getattr(first, "text", "")
        if isinstance(response, str):
            return response
        if isinstance(response, list) and response:
            first = response[0]
            return getattr(first, "text", "") or getattr(first, "generation", "") or str(first)
        return str(response)

    @staticmethod
    def _get_doc_id(doc: Document) -> str:
        return str(doc.metadata.get("chunk_id") or doc.metadata.get("message_id") or hash(doc.page_content))

    @staticmethod
    def _parse_reranker_response(text: str) -> List[str]:
        ids: List[str] = []
        for line in text.splitlines():
            parts = line.split()
            for token in parts:
                if token.startswith("id="):
                    ids.append(token.split("=", 1)[1])
                    break
        return ids
