from fastapi import APIRouter, Query, HTTPException
from app.config import get_settings
from app.services.twelve_data import screen_stocks
router = APIRouter(prefix="/screener", tags=["screener"])
@router.get("")
def screener(market: str="US",limit: int=Query(default=20,ge=1,le=50),offset: int=Query(default=0,ge=0),min_price: float|None=Query(default=None,ge=0),max_price: float|None=Query(default=None,ge=0),min_change_percent: float|None=Query(default=None,ge=-100),max_change_percent: float|None=Query(default=None,le=10000)):
    settings=get_settings()
    if settings.environment.lower()=="production" and not settings.market_data_display_rights_confirmed:
        raise HTTPException(status_code=403,detail={"code":"market_data_display_rights_required","message":"A provider plan with public display rights is required for production screening."})
    return screen_stocks(market,limit,offset,min_price,max_price,min_change_percent,max_change_percent)
