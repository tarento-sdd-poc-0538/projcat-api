"""Admin-only audit read (TDD 3.6, REQ-37). Read only: there is no edit or delete path."""

from injector import inject

from src.business_services.base_business_service import BaseBusinessService
from src.business_services.entitlement_service import EntitlementService
from src.database.postgres.repository.audit_repository import AuditRepository
from src.database.postgres.repository.denial_repository import DenialRepository
from src.exceptions.base_exceptions import ForbiddenError, UnauthorizedError
from src.infra_services.postgres_service import PostgresService
from src.models.audit_models import AuditPage, AuditQuery, DenialEntryDraft, DenialReasonType


class AuditReadService(BaseBusinessService):
    @inject
    def __init__(
        self,
        postgres: PostgresService,
        entitlement: EntitlementService,
        audit: AuditRepository,
        denials: DenialRepository,
    ) -> None:
        super().__init__()
        self._postgres = postgres
        self._entitlement = entitlement
        self._audit = audit
        self._denials = denials

    async def read_entries(self, user_id: str, query: AuditQuery) -> AuditPage:
        scope = self._entitlement.open_directory_scope()
        caller = await self._entitlement.resolve_caller(scope, user_id)
        session_factory = self._postgres.get_session_factory()
        if not caller.employed:
            await self._denials.record(
                session_factory,
                DenialEntryDraft(caller_id=user_id, reason=DenialReasonType.NOT_EMPLOYED),
            )
            raise UnauthorizedError("Authentication required")
        if not caller.is_admin:
            await self._denials.record(
                session_factory,
                DenialEntryDraft(caller_id=user_id, reason=DenialReasonType.NOT_ADMIN),
            )
            raise ForbiddenError("Admin access required")
        async with session_factory() as session:
            items = await self._audit.list_entries(session, query)
        return AuditPage(items=items, limit=query.limit, offset=query.offset)
