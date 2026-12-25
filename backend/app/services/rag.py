"""Small, dependency-free retrieval layer for MarketMind's public research context."""
from __future__ import annotations

import re
from pathlib import Path
from typing import Any

from fastapi import HTTPException

from app.services.news_feed import fetch_news

_KNOWLEDGE_DIR = Path(__file__).resolve().parents[1] / "knowledge"
_STOP_WORDS = {
    "about", "after", "also", "among", "and", "are", "because", "been", "before",
    "being", "between", "but", "can", "could", "does", "from", "have", "into",
    "its", "market", "more", "most", "other", "over", "should", "that", "the",
    "their", "them", "then", "there", "these", "they", "this", "those", "through",
    "under", "very", "was", "were", "what", "when", "where", "which", "while",
    "with", "would", "your", "company", "stock", "stocks", "share", "shares",
}


def _tokens(value: str) -> set[str]:
    return {
        token for token in re.findall(r"[a-zA-Z0-9]{2,}", value.casefold())
        if token not in _STOP_WORDS
    }


def _knowledge_documents() -> list[dict[str, Any]]:
    documents = []
    if not _KNOWLEDGE_DIR.exists():
        return documents
    for path in sorted(_KNOWLEDGE_DIR.glob("*.md")):
        content = path.read_text(encoding="utf-8")
        sections = re.split(r"(?m)(?=^## )", content)
        for index, section in enumerate(sections):
            text = section.strip()
            if not text:
                continue
            heading = next((line.lstrip("# ").strip() for line in text.splitlines() if line.startswith("#")), path.stem)
            documents.append({
                "id": f"kb:{path.stem}:{index}",
                "title": heading,
                "content": text[:5000],
                "source": "MarketMind research guide",
                "url": None,
                "published_at": None,
                "kind": "knowledge_base",
            })
    return documents


def retrieve_context(message: str, market: str = "US", symbols: list[str] | None = None, limit: int = 6) -> dict[str, Any]:
    """Retrieve local methodology notes and relevant public headlines; never scrape article bodies."""
    query = message + " " + " ".join(symbols or [])
    query_tokens = _tokens(query)
    candidates = _knowledge_documents()
    warnings: list[str] = []
    news_symbol = (symbols or [None])[0]
    try:
        news_payload = fetch_news(market=market, symbol=news_symbol, limit=15)
        for item in news_payload.get("results", []):
            candidates.append({
                "id": "news:" + str(item.get("url", "")),
                "title": item.get("title", ""),
                "content": item.get("title", ""),
                "source": item.get("source", "Publisher"),
                "url": item.get("url"),
                "published_at": item.get("published_at"),
                "kind": "news_headline",
            })
    except HTTPException as exc:
        detail = exc.detail
        warnings.append(detail.get("message", "Market news retrieval is temporarily unavailable.") if isinstance(detail, dict) else str(detail))

    ranked = []
    for item in candidates:
        item_tokens = _tokens(item["title"] + " " + item["content"])
        overlap = len(query_tokens & item_tokens)
        if item["kind"] == "knowledge_base" and not overlap:
            continue
        if item["kind"] == "news_headline" and not overlap:
            continue
        score = overlap / max(len(query_tokens), 1)
        ranked.append((score, item))
    ranked.sort(key=lambda pair: (pair[0], pair[1]["kind"] == "news_headline"), reverse=True)
    selected = [item for _, item in ranked[:limit]]
    sources = [{
        "id": item["id"],
        "title": item["title"],
        "publisher": item["source"],
        "url": item["url"],
        "published_at": item["published_at"],
        "type": item["kind"],
    } for item in selected]
    context = "\n\n".join(
        f"[{index + 1}] {item['title']}\nSource: {item['source']}\n"
        f"Published: {item['published_at'] or 'not supplied'}\n"
        f"URL: {item['url'] or 'internal MarketMind research guide'}\n"
        f"Content: {item['content']}"
        for index, item in enumerate(selected)
    )
    return {"context": context, "sources": sources, "warnings": warnings}
