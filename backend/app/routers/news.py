from fastapi import APIRouter, Query
from app.services.news_feed import fetch_news
router = APIRouter(prefix="/news", tags=["news"])
@router.get("")
def list_news(market: str = "US", symbol: str | None = None, limit: int = Query(default=20, ge=1, le=50)):
    return fetch_news(market=market, symbol=symbol, limit=limit)
