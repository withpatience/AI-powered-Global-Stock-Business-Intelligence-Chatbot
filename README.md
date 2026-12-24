# MarketMind — Global Stock & Business Intelligence

A TradingView-inspired global market research terminal for **US, China and India** equities.

## Included in this UI PR
- Dark, responsive market-terminal layout inspired by professional charting platforms.
- Searchable symbol selector and watchlist.
- Sample US, Hong Kong and Indian market instruments.
- Interactive candlestick and volume charts powered by TradingView Lightweight Charts.
- Company overview, financials, technicals and profile tab placeholders.
- Market intelligence headlines and AI research prompt panel.
- Desktop and mobile responsive layout.

## Run locally

Open `index.html` in a browser, or run:

```bash
python -m http.server 8000
```

Then visit http://localhost:8000.

## Important data disclaimer

**All prices, index values, company metrics, chart candles and headlines are illustrative demo content, not live market information.** The interface labels the feed as demo data. The AI chat is a UI placeholder and does not call a model yet. Do not use these values for investment decisions.

Before production, connect licensed market-data and news APIs, validate exchange coverage and redistribution rights, add source timestamps and attribution, backend endpoints, authentication and security controls.

## Stack
- HTML, CSS and vanilla JavaScript
- TradingView Lightweight Charts (CDN)
- Google Fonts (CDN)

## Next milestones
1. FastAPI backend and provider adapters.
2. Licensed US / China / India quotes, fundamentals and news.
3. Daily ingestion and source-linked AI summaries.
4. Company research RAG, screening and alert workflows.
5. Authentication, persistence, monitoring and deployment.
