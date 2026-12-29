"""Liveness route (public)."""

from fastapi import APIRouter

from src.models.health_models import HealthResponse

health_router = APIRouter()


@health_router.get("/health", response_model=HealthResponse)
async def health() -> HealthResponse:
    return HealthResponse(status="ok")
