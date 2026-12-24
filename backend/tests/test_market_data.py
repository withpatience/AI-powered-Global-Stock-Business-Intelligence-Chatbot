from fastapi.testclient import TestClient
from app.main import app
from app.services import twelve_data

client = TestClient(app)


def test_stock_search_requires_api_key(monkeypatch):
    from app.config import get_settings
    monkeypatch.setattr(get_settings(), "market_data_api_key", None)
    response = client.get("/api/stocks/search", params={"query": "apple", "market": "US"})
    assert response.status_code == 503
    assert response.json()["detail"]["code"] == "market_data_not_configured"


def test_stock_directory_paginates_and_filters(monkeypatch):
    monkeypatch.setattr(twelve_data, "_get", lambda endpoint, params: {"data": [
        {"symbol": "AAPL", "name": "Apple", "exchange": "NASDAQ", "country": "United States", "currency": "USD"},
        {"symbol": "RELIANCE", "name": "Reliance", "exchange": "NSE", "country": "India", "currency": "INR"},
        {"symbol": "MSFT", "name": "Microsoft", "exchange": "NASDAQ", "country": "United States", "currency": "USD"},
    ]})
    twelve_data._stock_cache.clear()
    result = twelve_data.list_stocks("US", limit=1, offset=1)
    assert result["count"] == 2
    assert result["results"][0]["symbol"] == "MSFT"


def test_news_feed_parses_headlines(monkeypatch):
    from app.services import news_feed
    class FakeResponse:
        content = b"<rss><channel><item><title>Markets rise</title><link>https://example.com/story</link><pubDate>Wed, 24 Dec 2026 10:00:00 GMT</pubDate><source>Example News</source></item></channel></rss>"
        def raise_for_status(self): pass
    monkeypatch.setattr(news_feed.httpx, "get", lambda *args, **kwargs: FakeResponse())
    result = news_feed.fetch_news("INDIA", limit=5)
    assert result["results"][0]["title"] == "Markets rise"
    assert result["results"][0]["source"] == "Example News"


def test_screener_rejects_unknown_market():
    response = client.get("/api/screener", params={"market": "MARS"})
    assert response.status_code == 422
