from fastapi import APIRouter

from app.dependencies import provider_not_configured

router = APIRouter(prefix="/news", tags=["news"])


@router.get("")
def list_news(symbol: str | None = None, limit: int = 20):
    provider_not_configured("news provider")
