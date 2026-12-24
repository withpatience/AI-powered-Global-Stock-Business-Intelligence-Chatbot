from fastapi import APIRouter, Query

from app.dependencies import provider_not_configured

router = APIRouter(prefix="/stock", tags=["stocks"])


@router.get("/{symbol}")
def get_stock(symbol: str):
    provider_not_configured("market-data provider")


@router.get("/{symbol}/chart")
def get_stock_chart(
    symbol: str,
    interval: str = Query(default="1d", pattern="^(1m|5m|15m|1h|1d|1wk|1mo)$"),
    period: str = Query(default="1mo", pattern="^(1d|5d|1mo|3mo|6mo|1y|5y)$"),
):
    provider_not_configured("historical market-data provider")
