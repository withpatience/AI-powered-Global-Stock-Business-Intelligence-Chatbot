# MarketMind AI — FastAPI backend

This folder contains the first backend foundation. It is intentionally honest about its current state: health checks work, API routes and input validation exist, but live market data, news, company fundamentals, and AI responses are **not connected yet**. Data endpoints return HTTP 503 with a clear `provider_not_configured` response instead of inventing prices or headlines.

## 1. What the backend does

The frontend will call this API over HTTP. FastAPI receives each request, validates its inputs, calls a service/provider, and returns JSON. The API is split into routers so each feature can grow independently.

## 2. Run locally

Use Python 3.11 or newer.

```bash
cd backend
python -m venv .venv
```

Activate the environment:

- macOS/Linux: `source .venv/bin/activate`
- Windows PowerShell: `.venv\Scripts\Activate.ps1`

Install and run:

```bash
pip install -r requirements.txt
cp .env.example .env
uvicorn app.main:app --reload
```

On Windows, copy `.env.example` to `.env` manually if `cp` is unavailable.

Open:
- API docs: http://127.0.0.1:8000/docs
- Health check: http://127.0.0.1:8000/health
- Root: http://127.0.0.1:8000/

## 3. Available routes

| Method | Route | Current behavior |
|---|---|---|
| GET | `/health` | Working health check |
| GET | `/api/market/overview` | 503 until market-data provider is connected |
| GET | `/api/stock/{symbol}` | 503 until market-data provider is connected |
| GET | `/api/stock/{symbol}/chart` | Validates interval/period; then 503 |
| GET | `/api/news` | 503 until news provider is connected |
| POST | `/api/chat` | Validates chat request; then 503 until LLM is connected |
| GET | `/api/screener` | 503 until market data/fundamentals are connected |
| GET | `/api/company/{symbol}` | 503 until company data/filings are connected |

FastAPI generates interactive OpenAPI docs at `/docs`.

## 4. Connect the frontend

The frontend should call endpoints such as `http://127.0.0.1:8000/api/stock/NVDA`. The CORS allow-list is configured in `.env` using `ALLOWED_ORIGINS`. Add the exact origin used by your local frontend or deployed site. Do not use a wildcard in production when credentials are enabled.

## 5. Environment variables and secrets

Copy `.env.example` to `.env`. Put provider credentials in `.env` or your hosting provider's secret manager. The real `.env` is ignored by Git. Never paste API keys into source code or commit them.

## 6. Run tests

```bash
pip install -r requirements.txt
pytest
```

## 7. Next implementation steps

1. Choose a market-data provider whose free tier and redistribution terms fit the product.
2. Implement a provider adapter in a service module; normalize US and Indian/Chinese exchange symbols and currencies.
3. Add news ingestion with source URLs, publication timestamps, and deduplication.
4. Connect an LLM with retrieval from trusted filings/news and citations.
5. Add a database for users, watchlists, saved research, and cached provider responses.
6. Add authentication, rate limits, logging, and deployment configuration before public launch.

Market information can be delayed or licensed. Display provider, exchange, currency, timestamp, and delay status in the product. AI output is informational, not investment advice.
