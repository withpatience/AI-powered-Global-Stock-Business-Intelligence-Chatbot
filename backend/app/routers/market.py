from fastapi import APIRouter

from app.dependencies import provider_not_configured

router = APIRouter(prefix="/market", tags=["market"])


@router.get("/overview")
def market_overview():
    provider_not_configured("market-data provider")
