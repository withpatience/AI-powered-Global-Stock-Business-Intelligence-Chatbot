from fastapi import APIRouter, Query
from app.config import get_settings
from app.services.twelve_data import quote_stock, stock_chart
from fastapi import HTTPException
router = APIRouter(prefix="/stock", tags=["stocks"])
def _require_display_rights():
    settings=get_settings()
    if settings.environment.lower()=="production" and not settings.market_data_display_rights_confirmed:
        raise HTTPException(status_code=403,detail={"code":"market_data_display_rights_required","message":"The provider plan must explicitly permit public display/redistribution before production quotes are served."})
@router.get("/{symbol}")
def get_stock(symbol: str):
    _require_display_rights()
    return quote_stock(symbol)
@router.get("/{symbol}/chart")
def get_stock_chart(symbol: str, interval: str=Query(default="1day",pattern="^(1min|5min|15min|30min|1h|1day|1week|1month)$"), outputsize: int=Query(default=90,ge=1,le=5000)):
    _require_display_rights()
    return stock_chart(symbol,interval=interval,outputsize=outputsize)
