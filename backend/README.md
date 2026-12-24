# MarketMind AI — FastAPI backend

Includes provider-backed stock search, symbol directory, quote/chart endpoints, a bounded screener, and headline-only financial news for US, China/Hong Kong, and India.

## Routes

| Method | Route | Description |
|---|---|---|
| GET | `/api/stocks/search?query=apple&market=US` | Search ticker/company |
| GET | `/api/stocks?market=INDIA&limit=50&offset=0` | Paginated provider symbol directory |
| GET | `/api/stock/AAPL` | Quote |
| GET | `/api/stock/AAPL/chart?interval=1day&outputsize=90` | Historical candles |
| GET | `/api/news?market=CHINA&limit=20` | Market headlines |
| GET | `/api/news?market=US&symbol=AAPL` | Company headlines |
| GET | `/api/screener?market=US&min_price=10&min_change_percent=1` | Price/change screener |

Markets: `US`, `CHINA` (China/Hong Kong), `INDIA`.

## Setup

Python 3.11+:

```bash
cd backend
python -m venv .venv
# Windows PowerShell: .venv\\Scripts\\Activate.ps1
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
```

Copy `.env.example` to `.env`, add your Twelve Data key, then run:

```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

API docs: `http://127.0.0.1:8000/docs`. Get an API key at [Twelve Data](https://twelvedata.com/).

## Provider limits and licensing

Twelve Data's Basic/free tier is intended for testing/internal use, not public display. It provides a limited daily credit allowance (currently 800 credits/day) and international exchange coverage is plan-dependent. Batch quotes consume credits per symbol. See [pricing](https://twelvedata.com/pricing) and [business pricing](https://twelvedata.com/pricing-business). This integration does not promise complete coverage or real-time data for every US, Chinese/Hong Kong or Indian listing.

The app refuses public production quote/chart/screener requests unless `MARKET_DATA_DISPLAY_RIGHTS_CONFIRMED=true`. Set this only after your provider contract explicitly permits public display and redistribution for the exchanges in scope. The symbol reference directory is not proof of quote entitlement. Data may be delayed.

## News

Headline, publisher, timestamp and original link are aggregated from Google News RSS. Article body text is not republished. Publisher terms still apply; confirm commercial usage rights before launch. RSS availability/relevance are not guaranteed.

## CORS and privacy

Set `ALLOWED_ORIGINS` to the exact deployed frontend origin. Codespaces forwarded domains are also allowed. No login, registration, authentication, profiles, or user database is implemented.

## Tests

```bash
pytest -v
```

Tests use mocked responses and do not spend API credits.

## Known limitations

- Symbol universe depends on provider country catalog and exchange coverage.
- Screener filters price and percentage change only. Market cap, P/E, sector, revenue and other fundamentals require additional licensed fundamentals access and a later extension.
- Screener quote requests are capped at 50 symbols per page; add caching/pagination to control credit use.
- Company fundamentals and AI chat are not integrated in this PR.
