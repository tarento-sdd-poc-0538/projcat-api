"""Version 1 API: one router mounted at /api/v1."""

from fastapi import APIRouter

from src.api.v1.audit_routes import audit_router
from src.api.v1.project_read_routes import project_read_router

api_router = APIRouter(prefix="/api/v1")
api_router.include_router(project_read_router)
api_router.include_router(audit_router)
