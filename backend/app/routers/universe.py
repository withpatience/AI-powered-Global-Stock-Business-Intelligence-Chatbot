from fastapi import APIRouter, Query

from app.services.twelve_data import list_stocks, search_stocks

router = APIRouter(prefix="/stocks", tags=["stock universe"])


@router.get("/search")
def search(query: str = Query(min_length=1, max_length=80), market: str = "US", limit: int = Query(default=12, ge=1, le=30)):
    return search_stocks(query=query, market=market, limit=limit)


@router.get("")
def universe(market: str = "US", query: str | None = None, limit: int = Query(default=50, ge=1, le=200), offset: int = Query(default=0, ge=0)):
    return list_stocks(market=market, query=query, limit=limit, offset=offset)
