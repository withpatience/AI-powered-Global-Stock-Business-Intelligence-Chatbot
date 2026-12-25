from fastapi import APIRouter

from app.schemas import ChatRequest, ChatResponse
from app.services.llm import generate_answer
from app.services.rag import retrieve_context

router = APIRouter(prefix="/chat", tags=["AI research"])


@router.post("", response_model=ChatResponse)
def chat(request: ChatRequest) -> ChatResponse:
    retrieved = retrieve_context(
        message=request.message,
        market=request.market,
        symbols=request.symbols,
    )
    answer = generate_answer(request.message, retrieved["context"])
    return ChatResponse(
        answer=answer,
        provider_status="connected",
        sources=retrieved["sources"],
        retrieval_warnings=retrieved["warnings"],
    )
