"""Health check endpoint."""

from datetime import datetime

from fastapi import APIRouter

from github_stats.presentation.schemas.stats import HealthResponse

router = APIRouter(tags=["health"])

VERSION = "0.1.0"


@router.get(
    "/health",
    response_model=HealthResponse,
    summary="Health check",
    description="Check if the API is running and healthy.",
)
async def health_check() -> HealthResponse:
    """Return health status of the API.

    This endpoint is used for:
    - Kubernetes liveness/readiness probes
    - Load balancer health checks
    - Monitoring
    """
    return HealthResponse(
        status="healthy",
        version=VERSION,
        timestamp=datetime.now(),
    )


@router.get(
    "/health/ready",
    response_model=HealthResponse,
    summary="Readiness check",
    description="Check if the API is ready to accept requests.",
)
async def readiness_check() -> HealthResponse:
    """Return readiness status of the API.

    This endpoint checks if the API is ready to serve traffic.
    In a more complete implementation, this would check:
    - Database connectivity
    - External API availability
    - Cache availability
    """
    return HealthResponse(
        status="ready",
        version=VERSION,
        timestamp=datetime.now(),
    )


@router.get(
    "/health/live",
    response_model=HealthResponse,
    summary="Liveness check",
    description="Check if the API is alive.",
)
async def liveness_check() -> HealthResponse:
    """Return liveness status of the API."""
    return HealthResponse(
        status="alive",
        version=VERSION,
        timestamp=datetime.now(),
    )


@router.get(
    "/version",
    response_model=HealthResponse,
    summary="Get API version",
    description="Return the current API version.",
)
async def get_version() -> HealthResponse:
    """Return the API version."""
    return HealthResponse(
        status="ok",
        version=VERSION,
        timestamp=datetime.now(),
    )
