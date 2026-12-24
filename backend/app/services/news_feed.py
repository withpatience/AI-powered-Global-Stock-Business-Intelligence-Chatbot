"""Headline-only Google News RSS aggregation; articles remain on their publishers' sites."""
from __future__ import annotations

from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
from xml.etree import ElementTree

import httpx
from fastapi import HTTPException

_FEEDS = {
    "US": ("US", "en-US", "US:en", "US stock market equities earnings"),
    "CHINA": ("CN", "en-US", "CN:en", "China Hong Kong stock market equities earnings"),
    "INDIA": ("IN", "en-IN", "IN:en", "India stock market NSE BSE equities earnings"),
}


def fetch_news(market: str = "US", symbol: str | None = None, limit: int = 20) -> dict:
    key = market.upper()
    if key not in _FEEDS:
        raise HTTPException(status_code=422, detail="market must be US, CHINA, or INDIA")
    gl, hl, ceid, base_query = _FEEDS[key]
    query = f'"{symbol}" stock' if symbol else base_query
    url = "https://news.google.com/rss/search"
    try:
        response = httpx.get(url, params={"q": query, "hl": hl, "gl": gl, "ceid": ceid}, timeout=15.0, headers={"User-Agent": "MarketMindAI/0.1 (news RSS reader)"})
        response.raise_for_status()
        root = ElementTree.fromstring(response.content)
    except (httpx.HTTPError, ElementTree.ParseError) as exc:
        raise HTTPException(status_code=502, detail={"code": "news_feed_unavailable", "message": "The public news RSS feed could not be reached. Try again later."}) from exc
    items = []
    for item in root.findall("./channel/item"):
        title = item.findtext("title") or ""
        link = item.findtext("link") or ""
        published = item.findtext("pubDate")
        source_node = item.find("source")
        source = (source_node.text or "").strip() if source_node is not None else "Publisher"
        try:
            published_at = parsedate_to_datetime(published).astimezone(timezone.utc).isoformat() if published else None
        except (TypeError, ValueError, OverflowError):
            published_at = None
        if title and link:
            items.append({"title": title, "url": link, "source": source, "published_at": published_at, "market": key})
        if len(items) >= min(max(limit, 1), 50):
            break
    return {"market": key, "count": len(items), "results": items, "source": "Google News RSS", "note": "Headline and publisher link only. Articles remain subject to each publisher's terms."}
