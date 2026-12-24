from fastapi import APIRouter

from app.dependencies import provider_not_configured
from app.schemas import ChatRequest

router = APIRouter(prefix="/chat", tags=["AI research"])


@router.post("")
def chat(request: ChatRequest):
    # Request validation is ready; connect an LLM and retrieval pipeline in a later step.
    provider_not_configured("LLM provider")
