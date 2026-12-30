"""Injector container and two-phase service startup/shutdown."""

from collections.abc import Sequence

from injector import Injector, Module

from src.business_services.audit_read_service import AuditReadService
from src.business_services.base_business_service import BaseBusinessService
from src.business_services.entitlement_service import EntitlementService
from src.business_services.project_read_service import ProjectReadService
from src.business_services.tier_projection_service import TierProjectionService
from src.di.modules.business_services_module import BusinessServicesModule
from src.di.modules.infra_module import InfraModule
from src.infra_services.base_infra_service import BaseInfraService
from src.infra_services.directory_client_service import DirectoryClientService
from src.infra_services.postgres_service import PostgresService

# Keep in sync with InfraModule / BusinessServicesModule. Postgres goes first when added.
_INFRA_SERVICE_TYPES: tuple[type[BaseInfraService], ...] = (
    PostgresService,
    DirectoryClientService,
)
_BUSINESS_SERVICE_TYPES: tuple[type[BaseBusinessService], ...] = (
    EntitlementService,
    TierProjectionService,
    ProjectReadService,
    AuditReadService,
)

_injector: Injector | None = None


def configure_container(extra_modules: Sequence[Module] = ()) -> Injector:
    """Build the global injector. `extra_modules` bind after defaults and override them."""
    global _injector
    _injector = Injector([InfraModule(), BusinessServicesModule(), *extra_modules])
    return _injector


def get_container() -> Injector:
    if _injector is None:
        raise RuntimeError("configure_container() must be called before get_container()")
    return _injector


def provide_service[T](service_type: type[T]) -> T:
    return get_container().get(service_type)


def reset_container() -> None:
    global _injector
    _injector = None


async def initialize_all_services() -> None:
    for infra_type in _INFRA_SERVICE_TYPES:
        await provide_service(infra_type).initialize()
    for business_type in _BUSINESS_SERVICE_TYPES:
        await provide_service(business_type).initialize()


async def close_all_services() -> None:
    for business_type in _BUSINESS_SERVICE_TYPES:
        await provide_service(business_type).close()
    for infra_type in reversed(_INFRA_SERVICE_TYPES):
        await provide_service(infra_type).close()
