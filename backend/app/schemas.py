from typing import Any, Literal

from pydantic import BaseModel, Field


class ServiceStatus(BaseModel):
    service: str
    status: Literal["not_configured", "connected", "error"]
    message: str


class ApiStatus(BaseModel):
    status: Literal["ok"]
    app: str
    version: str


class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=4000)
    market: Literal["US", "CHINA", "INDIA"] = "US"
    symbols: list[str] = Field(default_factory=list, max_length=5)


class ChatResponse(BaseModel):
    answer: str
    provider_status: Literal["connected"]
    sources: list[dict[str, Any]] = Field(default_factory=list)
    retrieval_warnings: list[str] = Field(default_factory=list)
    disclaimer: str = "AI-generated research is informational only, not investment advice."


class StockSummary(BaseModel):
    symbol: str
    name: str | None = None
    exchange: str | None = None
    currency: str | None = None
    price: float | None = None
    change_percent: float | None = None
    as_of: str | None = None
    source: str | None = None
