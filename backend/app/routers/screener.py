from fastapi import APIRouter

from app.dependencies import provider_not_configured

router = APIRouter(prefix="/screener", tags=["screener"])


@router.get("")
def screen_stocks(
    market: str = "US",
    exchange: str | None = None,
    sector: str | None = None,
    min_price: float | None = None,
    max_price: float | None = None,
):
    provider_not_configured("market-data and fundamentals provider")
