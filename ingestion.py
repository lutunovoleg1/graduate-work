import re
from datetime import datetime
from typing import Any, Dict, List, Optional
from langchain_core.documents import Document

CANONICAL_FIELDS = [
    "channel_id",
    "channel_name",
    "message_id",
    "date",
    "author",
    "reply_to_message_id",
    "forwarded_from",
    "entities",
    "media_type",
    "raw_text",
    "normalized_text",
    "parent_id",
    "chunk_id",
]

ENTITY_PATTERNS = {
    "hashtag": re.compile(r"#\w+", re.UNICODE),
    "mention": re.compile(r"@\w+", re.UNICODE),
    "link": re.compile(r"https?://[\w\-./?=&%#]+", re.UNICODE),
}


def normalize_text(text: str) -> str:
    text = text or ""
    text = text.replace("\r\n", "\n").strip()
    text = re.sub(r"\s+", " ", text)
    return text


def extract_entities(text: str) -> List[Dict[str, Any]]:
    entities: List[Dict[str, Any]] = []
    for kind, pattern in ENTITY_PATTERNS.items():
        for match in pattern.finditer(text):
            entities.append({"type": kind, "text": match.group(0)})
    return entities


def parse_date(value: Any) -> Optional[str]:
    if isinstance(value, datetime):
        return value.isoformat()
    if isinstance(value, str) and value:
        try:
            return datetime.fromisoformat(value).isoformat()
        except ValueError:
            return value
    return None


def build_message_document(raw_post: Dict[str, Any], parent_id: Optional[str] = None, chunk_id: Optional[str] = None) -> Document:
    raw_text = raw_post.get("text", "")
    normalized_text = normalize_text(raw_text)
    metadata = {
        "channel_id": raw_post.get("channel_id"),
        "channel_name": raw_post.get("channel_name"),
        "message_id": str(raw_post.get("message_id", "")),
        "date": parse_date(raw_post.get("date")),
        "author": raw_post.get("author"),
        "reply_to_message_id": raw_post.get("reply_to_message_id"),
        "forwarded_from": raw_post.get("forwarded_from"),
        "entities": extract_entities(raw_text),
        "media_type": raw_post.get("media_type"),
        "raw_text": raw_text,
        "normalized_text": normalized_text,
        "parent_id": parent_id,
        "chunk_id": chunk_id,
    }
    return Document(page_content=normalized_text, metadata=metadata)


def split_long_message(text: str, chunk_size: int, chunk_overlap: int) -> List[str]:
    if not text:
        return [""]

    if len(text) <= chunk_size:
        return [text]

    words = text.split()
    if len(words) < 2:
        return [text[:chunk_size]]

    chunks: List[str] = []
    start = 0
    while start < len(words):
        end = min(start + chunk_size, len(words))
        chunk = " ".join(words[start:end])
        chunks.append(chunk)
        if end == len(words):
            break
        start = max(0, end - chunk_overlap)
    return chunks


def ingest_telegram_posts(raw_posts: List[Dict[str, Any]], chunk_size: int, chunk_overlap: int) -> List[Document]:
    canonical_docs: List[Document] = []
    for raw_post in raw_posts:
        message_id = str(raw_post.get("message_id", ""))
        canonical_doc = build_message_document(raw_post, parent_id=None, chunk_id=message_id)
        text = canonical_doc.page_content
        if len(text) > chunk_size * 1.5:
            chunks = split_long_message(text, chunk_size, chunk_overlap)
            for idx, chunk in enumerate(chunks, start=1):
                child_metadata = canonical_doc.metadata.copy()
                child_metadata["parent_id"] = message_id
                child_metadata["chunk_id"] = f"{message_id}:{idx}"
                canonical_docs.append(Document(page_content=chunk, metadata=child_metadata))
        else:
            canonical_docs.append(canonical_doc)
    return canonical_docs
