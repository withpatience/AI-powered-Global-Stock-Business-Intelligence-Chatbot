from fastapi import APIRouter

from app.dependencies import provider_not_configured

router = APIRouter(prefix="/company", tags=["companies"])


@router.get("/{symbol}")
def company_intelligence(symbol: str):
    provider_not_configured("company fundamentals and filings provider")
