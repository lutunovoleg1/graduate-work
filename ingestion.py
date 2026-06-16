import asyncio
import json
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


def _normalize_sender(sender: Any) -> Optional[str]:
    if sender is None:
        return None
    username = getattr(sender, "username", None)
    if username:
        return username
    first_name = getattr(sender, "first_name", None)
    last_name = getattr(sender, "last_name", None)
    if first_name or last_name:
        return " ".join(filter(None, [first_name, last_name]))
    return str(getattr(sender, "id", sender))


def _detect_media_type(message: Any) -> Optional[str]:
    if getattr(message, "photo", None) is not None:
        return "photo"
    if getattr(message, "video", None) is not None:
        return "video"
    if getattr(message, "document", None) is not None:
        return "document"
    if getattr(message, "web_preview", None) is not None:
        return "link"
    return None


async def _convert_telethon_message(message: Any, channel: Any) -> Dict[str, Any]:
    sender = await message.get_sender()
    text = getattr(message, "message", None) or ""
    if not text and getattr(message, "media", None) is not None:
        text = getattr(message.media, "caption", "") or ""

    forwarded_from = None
    if getattr(message, "fwd_from", None) is not None:
        fwd = message.fwd_from
        forwarded_from = getattr(fwd, "from_name", None) or str(getattr(fwd, "from_id", ""))

    return {
        "channel_id": str(getattr(channel, "id", "")),
        "channel_name": getattr(channel, "username", None) or getattr(channel, "title", None) or "",
        "message_id": str(getattr(message, "id", "")),
        "date": getattr(message, "date", None),
        "author": _normalize_sender(sender) or str(getattr(message, "sender_id", "")),
        "reply_to_message_id": str(getattr(message, "reply_to_msg_id", None)) if getattr(message, "reply_to_msg_id", None) else None,
        "forwarded_from": forwarded_from,
        "entities": [],
        "media_type": _detect_media_type(message),
        "text": text,
    }


def fetch_telegram_channel_posts(
    api_id: int,
    api_hash: str,
    channel_username: str,
    limit: int = 200,
    session_name: str = "telegram_session",
) -> List[Dict[str, Any]]:
    try:
        from telethon import TelegramClient
    except ImportError as exc:
        raise ImportError(
            "Telethon не установлен. Установите его командой `pip install telethon`."
        ) from exc

    async def _fetch() -> List[Dict[str, Any]]:
        async with TelegramClient(session_name, api_id, api_hash) as client:
            channel = await client.get_entity(channel_username)
            messages = await client.get_messages(channel, limit=limit)
            raw_posts: List[Dict[str, Any]] = []
            for message in reversed(messages):
                raw_posts.append(await _convert_telethon_message(message, channel))
            return raw_posts

    return asyncio.run(_fetch())


def _render_export_text(value: Any) -> str:
    if isinstance(value, str):
        return value
    if isinstance(value, list):
        rendered = []
        for item in value:
            if isinstance(item, str):
                rendered.append(item)
            elif isinstance(item, dict):
                rendered.append(_render_export_text(item.get("text", "")))
        return "".join(rendered)
    if isinstance(value, dict):
        return _render_export_text(value.get("text", ""))
    return ""


def ingest_telegram_export(export_path: str, chunk_size: int, chunk_overlap: int) -> List[Document]:
    with open(export_path, "r", encoding="utf-8") as f:
        data = json.load(f)

    raw_posts: List[Dict[str, Any]] = []
    for chat in data.get("chats", []):
        channel_name = chat.get("name") or chat.get("title") or ""
        channel_id = str(chat.get("id", channel_name))
        for message in chat.get("messages", []):
            if message.get("type") != "message":
                continue
            text = _render_export_text(message.get("text", ""))
            if not text and message.get("action"):
                text = str(message.get("action"))
            raw_posts.append({
                "channel_id": channel_id,
                "channel_name": channel_name,
                "message_id": str(message.get("id", "")),
                "date": message.get("date"),
                "author": message.get("from", message.get("forwarded_from", "")),
                "reply_to_message_id": None,
                "forwarded_from": message.get("forwarded_from", None),
                "media_type": "photo" if message.get("photo") else "video" if message.get("video") else "document" if message.get("document") else None,
                "text": text,
            })

    return ingest_telegram_posts(raw_posts, chunk_size=chunk_size, chunk_overlap=chunk_overlap)


def fetch_telegram_tme_posts(channel_username: str, limit: int = 200) -> List[Dict[str, Any]]:
    try:
        import requests
        from bs4 import BeautifulSoup
    except ImportError as exc:
        raise ImportError(
            "requests и beautifulsoup4 не установлены. Установите их: pip install requests beautifulsoup4"
        ) from exc

    url = f"https://t.me/s/{channel_username}"
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/114.0.0.0 Safari/537.36"
    }
    response = requests.get(url, headers=headers, timeout=20)
    response.raise_for_status()

    soup = BeautifulSoup(response.text, "html.parser")
    messages = []
    for message_node in soup.select("div.tgme_widget_message")[:limit]:
        text_node = message_node.select_one("div.tgme_widget_message_text")
        link_node = message_node.select_one("a.tgme_widget_message_date")
        date_node = message_node.select_one("time")
        text = text_node.get_text(" ", strip=True) if text_node else ""
        message_id = None
        if link_node and link_node.has_attr("href"):
            href = link_node["href"]
            message_id = href.split("/")[-1]
        messages.append({
            "channel_id": channel_username,
            "channel_name": channel_username,
            "message_id": str(message_id or ""),
            "date": date_node["datetime"] if date_node and date_node.has_attr("datetime") else (date_node.get_text(strip=True) if date_node else None),
            "author": channel_username,
            "reply_to_message_id": None,
            "forwarded_from": None,
            "media_type": None,
            "text": text,
        })

    return messages
