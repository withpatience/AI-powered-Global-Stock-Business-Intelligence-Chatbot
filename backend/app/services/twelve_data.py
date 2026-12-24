"""Twelve Data adapter. API keys stay server-side; responses are normalized for the UI."""
from __future__ import annotations

from time import monotonic
from typing import Any

import httpx
from fastapi import HTTPException

from app.config import get_settings

BASE_URL = "https://api.twelvedata.com"
_COUNTRIES = {
    "US": {"United States"},
    "INDIA": {"India"},
    "CHINA": {"China", "Hong Kong"},
}
_stock_cache: dict[str, tuple[float, list[dict[str, Any]]]] = {}


def _get(endpoint: str, params: dict[str, Any]) -> Any:
    settings = get_settings()
    if not settings.market_data_api_key:
        raise HTTPException(
            status_code=503,
            detail={"code": "market_data_not_configured", "message": "Add MARKET_DATA_API_KEY to backend/.env. See backend/README.md."},
        )
    try:
        response = httpx.get(
            f"{BASE_URL}/{endpoint.lstrip('/')}",
            params=params,
            headers={"Authorization": f"apikey {settings.market_data_api_key}"},
            timeout=20.0,
        )
    except httpx.RequestError as exc:
        raise HTTPException(status_code=502, detail={"code": "market_data_unavailable", "message": "Market-data provider could not be reached."}) from exc
    if response.status_code == 429:
        raise HTTPException(status_code=429, detail={"code": "provider_rate_limit", "message": "Market-data provider rate limit reached. Try again later."})
    if response.status_code >= 400:
        raise HTTPException(status_code=502, detail={"code": "market_data_provider_error", "message": f"Market-data provider returned HTTP {response.status_code}."})
    try:
        payload = response.json()
    except ValueError as exc:
        raise HTTPException(status_code=502, detail={"code": "invalid_provider_response", "message": "Market-data provider returned invalid JSON."}) from exc
    if isinstance(payload, dict) and payload.get("status") == "error":
        message = str(payload.get("message", "Provider request failed"))
        code = "provider_rate_limit" if "limit" in message.lower() or "credits" in message.lower() else "market_data_provider_error"
        status = 429 if code == "provider_rate_limit" else 502
        raise HTTPException(status_code=status, detail={"code": code, "message": message})
    return payload


def _market_country(market: str) -> set[str]:
    key = market.upper()
    if key not in _COUNTRIES:
        raise HTTPException(status_code=422, detail="market must be US, CHINA, or INDIA")
    return _COUNTRIES[key]


def list_stocks(market: str = "US", query: str | None = None, limit: int = 50, offset: int = 0) -> dict[str, Any]:
    countries = _market_country(market)
    cache_key = ",".join(sorted(countries))
    cached = _stock_cache.get(cache_key)
    if not cached or monotonic() - cached[0] > 6 * 60 * 60:
        # Reference data is refreshed by Twelve Data several times per day.
        country_arg = next(iter(countries)) if len(countries) == 1 else None
        params: dict[str, Any] = {"country": country_arg} if country_arg else {}
        payload = _get("stocks", params)
        rows = payload.get("data", []) if isinstance(payload, dict) else []
        if not isinstance(rows, list):
            rows = []
        _stock_cache[cache_key] = (monotonic(), rows)
        cached_rows = rows
    else:
        cached_rows = cached[1]
    normalized = []
    q = (query or "").strip().casefold()
    for item in cached_rows:
        country = str(item.get("country", ""))
        if country not in countries:
            continue
        symbol = str(item.get("symbol", ""))
        name = str(item.get("name", ""))
        if q and q not in symbol.casefold() and q not in name.casefold():
            continue
        normalized.append({
            "symbol": symbol,
            "name": name,
            "exchange": item.get("exchange"),
            "country": country,
            "currency": item.get("currency"),
            "type": item.get("type"),
            "provider": "Twelve Data",
        })
    total = len(normalized)
    return {"market": market.upper(), "count": total, "offset": offset, "limit": limit, "results": normalized[offset:offset + limit], "source": "Twelve Data reference data"}


def search_stocks(query: str, market: str = "US", limit: int = 12) -> dict[str, Any]:
    _market_country(market)
    if not query.strip():
        return {"market": market.upper(), "results": [], "source": "Twelve Data"}
    payload = _get("symbol_search", {"symbol": query.strip()})
    rows = payload.get("data", []) if isinstance(payload, dict) else []
    countries = _market_country(market)
    results = []
    for item in rows if isinstance(rows, list) else []:
        country = str(item.get("country", ""))
        if country in countries:
            results.append({
                "symbol": item.get("symbol"),
                "name": item.get("instrument_name") or item.get("name"),
                "exchange": item.get("exchange"),
                "country": country,
                "currency": item.get("currency"),
                "type": item.get("instrument_type") or item.get("type"),
                "provider": "Twelve Data",
            })
    return {"market": market.upper(), "results": results[:limit], "source": "Twelve Data symbol search"}


def quote_stock(symbol: str) -> dict[str, Any]:
    payload = _get("quote", {"symbol": symbol})
    return _normalize_quote(payload, symbol)


def _normalize_quote(payload: Any, fallback_symbol: str = "") -> dict[str, Any]:
    if not isinstance(payload, dict):
        raise HTTPException(status_code=502, detail={"code": "invalid_provider_response", "message": "Quote response was not an object."})
    return {
        "symbol": payload.get("symbol", fallback_symbol),
        "name": payload.get("name"),
        "exchange": payload.get("exchange"),
        "currency": payload.get("currency"),
        "price": _number(payload.get("close") or payload.get("price")),
        "change": _number(payload.get("change")),
        "change_percent": _number(payload.get("percent_change")),
        "volume": _number(payload.get("volume")),
        "as_of": payload.get("datetime") or payload.get("timestamp"),
        "source": "Twelve Data",
        "data_note": "Availability, delay and exchange coverage depend on your Twelve Data plan.",
    }


def _number(value: Any) -> float | None:
    try:
        return float(value) if value not in (None, "", "None") else None
    except (TypeError, ValueError):
        return None


def stock_chart(symbol: str, interval: str = "1day", outputsize: int = 90) -> dict[str, Any]:
    payload = _get("time_series", {"symbol": symbol, "interval": interval, "outputsize": outputsize, "timezone": "UTC"})
    values = payload.get("values", []) if isinstance(payload, dict) else []
    candles = []
    for row in values if isinstance(values, list) else []:
        try:
            candles.append({
                "time": row.get("datetime"),
                "open": float(row["open"]),
                "high": float(row["high"]),
                "low": float(row["low"]),
                "close": float(row["close"]),
                "volume": float(row.get("volume") or 0),
            })
        except (KeyError, TypeError, ValueError):
            continue
    return {"symbol": symbol, "interval": interval, "values": list(reversed(candles)), "source": "Twelve Data", "as_of": values[0].get("datetime") if values else None}


def screen_stocks(market: str = "US", limit: int = 20, offset: int = 0, min_price: float | None = None, max_price: float | None = None, min_change_percent: float | None = None, max_change_percent: float | None = None) -> dict[str, Any]:
    # Keep each request bounded: Twelve Data charges credits per symbol even for batch quotes.
    limit = min(max(limit, 1), 50)
    directory = list_stocks(market=market, limit=limit, offset=offset)
    symbols = [f"{row['symbol']}:{row['exchange']}" if row.get("exchange") else row["symbol"] for row in directory["results"]]
    if not symbols:
        return {"market": market, "count": 0, "results": [], "source": "Twelve Data", "note": "No symbols in this page."}
    payload = _get("quote", {"symbol": ",".join(symbols)})
    quotes = []
    if isinstance(payload, dict) and "symbol" in payload:
        quotes = [_normalize_quote(payload)]
    elif isinstance(payload, dict):
        for key, value in payload.items():
            if isinstance(value, dict) and value.get("status") != "error":
                quotes.append(_normalize_quote(value, key))
    filtered = []
    for quote in quotes:
        price, change = quote.get("price"), quote.get("change_percent")
        if min_price is not None and (price is None or price < min_price): continue
        if max_price is not None and (price is None or price > max_price): continue
        if min_change_percent is not None and (change is None or change < min_change_percent): continue
        if max_change_percent is not None and (change is None or change > max_change_percent): continue
        filtered.append(quote)
    filtered.sort(key=lambda item: item.get("change_percent") if item.get("change_percent") is not None else -1e9, reverse=True)
    return {"market": market.upper(), "count": len(filtered), "results": filtered, "source": "Twelve Data", "note": f"Screened this page of up to {limit} symbols. Each quoted symbol consumes provider credits; use pagination to explore the broad universe."}
