"""
Presentation Layer: Status Routes
FastAPI endpoints for system health and status.
"""
from datetime import datetime

from fastapi import APIRouter

from ..dependencies import get_container
from ..models import HealthResponse

router = APIRouter(prefix="/status", tags=["status"])


@router.get(
    "/health",
    response_model=HealthResponse,
)
async def health_check() -> HealthResponse:
    """
    Health check endpoint for monitoring.
    Returns system status and service availability.
    """
    container = get_container()
    
    # Check service health
    services = {
        "database": "unknown",
        "cache": "unknown",
        "llm": "unknown",
    }
    
    # Check cache
    try:
        cache_healthy = await container.cache_service.ping()
        services["cache"] = "healthy" if cache_healthy else "unhealthy"
    except Exception:
        services["cache"] = "unhealthy"
    
    # Check LLM
    try:
        model_name = container.llm_provider.get_model_name()
        services["llm"] = f"healthy ({model_name})"
    except Exception:
        services["llm"] = "unhealthy"
    
    # Overall status
    overall_status = "healthy" if all(
        "healthy" in s for s in services.values()
    ) else "degraded"
    
    return HealthResponse(
        status=overall_status,
        timestamp=datetime.utcnow(),
        version="1.0.0",
        services=services,
    )
