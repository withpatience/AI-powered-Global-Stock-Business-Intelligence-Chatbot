from fastapi import APIRouter

from app.config import get_settings
from app.schemas import ApiStatus

router = APIRouter(tags=["health"])


@router.get("/health", response_model=ApiStatus)
def health():
    return ApiStatus(status="ok", app=get_settings().app_name, version="0.1.0")
