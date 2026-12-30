"""Business service bindings."""

from injector import Binder, Module, singleton

from src.business_services.audit_read_service import AuditReadService
from src.business_services.entitlement_service import EntitlementService
from src.business_services.project_read_service import ProjectReadService
from src.business_services.tier_projection_service import TierProjectionService


class BusinessServicesModule(Module):
    def configure(self, binder: Binder) -> None:
        binder.bind(EntitlementService, scope=singleton)
        binder.bind(TierProjectionService, scope=singleton)
        binder.bind(ProjectReadService, scope=singleton)
        binder.bind(AuditReadService, scope=singleton)
