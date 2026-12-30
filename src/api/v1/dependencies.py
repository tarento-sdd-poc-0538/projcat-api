"""Dependencies shared by v1 routes: authenticated caller and service getters."""

from fastapi import Request

from src.business_services.audit_read_service import AuditReadService
from src.business_services.project_read_service import ProjectReadService
from src.di.dependency_container import provide_service
from src.exceptions.base_exceptions import UnauthorizedError
from src.models.auth_models import AuthContext


def get_auth_context(request: Request) -> AuthContext:
    """The verified caller set by AuthMiddleware; a route reached without one is denied."""
    context = getattr(request.state, "auth", None)
    if not isinstance(context, AuthContext):
        raise UnauthorizedError("Authentication required")
    return context


def get_project_read_service() -> ProjectReadService:
    return provide_service(ProjectReadService)


def get_audit_read_service() -> AuditReadService:
    return provide_service(AuditReadService)
