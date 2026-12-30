"""Audit read (admin only). GET is the only method: entries are never edited or deleted."""

from typing import Annotated

from fastapi import APIRouter, Depends, Query

from src.api.v1.dependencies import get_audit_read_service, get_auth_context
from src.business_services.audit_read_service import AuditReadService
from src.models.audit_models import AuditPage, AuditQuery
from src.models.auth_models import AuthContext

audit_router = APIRouter(prefix="/audit-entries", tags=["audit"])


@audit_router.get("", response_model=AuditPage)
async def read_audit_entries(
    auth: Annotated[AuthContext, Depends(get_auth_context)],
    service: Annotated[AuditReadService, Depends(get_audit_read_service)],
    query: Annotated[AuditQuery, Query()],
) -> AuditPage:
    return await service.read_entries(auth.user_id, query)
