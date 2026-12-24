from fastapi import HTTPException, status


def provider_not_configured(provider: str) -> None:
    """Fail honestly until a real provider is configured; never return fake market data."""
    raise HTTPException(
        status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
        detail={
            "code": "provider_not_configured",
            "provider": provider,
            "message": f"{provider} is not configured yet. Add credentials and implement its service adapter.",
        },
    )
