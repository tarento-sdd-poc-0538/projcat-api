"""Record read and list through entitlement and projection; denials are recorded (REQ-38)."""

import uuid

from injector import inject

from src.business_services.base_business_service import BaseBusinessService
from src.business_services.entitlement_service import EntitlementService
from src.business_services.tier_projection_service import TierProjectionService
from src.database.postgres.repository.denial_repository import DenialRepository
from src.database.postgres.repository.membership_repository import MembershipRepository
from src.database.postgres.repository.project_repository import ProjectRepository
from src.exceptions.base_exceptions import NotFoundError, UnauthorizedError
from src.infra_services.postgres_service import PostgresService
from src.models.audit_models import DenialEntryDraft, DenialReasonType
from src.models.entitlement_models import CallerState
from src.models.project_models import ProjectPage, ProjectReadResult, TierType

# A record read asks for the whole record, i.e. up to the highest tier (REQ-38 "requested tier").
_REQUESTED_TIER = TierType.COMMERCIAL


class ProjectReadService(BaseBusinessService):
    @inject
    def __init__(
        self,
        postgres: PostgresService,
        entitlement: EntitlementService,
        projection: TierProjectionService,
        projects: ProjectRepository,
        memberships: MembershipRepository,
        denials: DenialRepository,
    ) -> None:
        super().__init__()
        self._postgres = postgres
        self._entitlement = entitlement
        self._projection = projection
        self._projects = projects
        self._memberships = memberships
        self._denials = denials

    async def _employed_caller(self, user_id: str) -> CallerState:
        """Resolve the caller (fail closed) and deny exited/unknown callers with a denial entry."""
        scope = self._entitlement.open_directory_scope()
        caller = await self._entitlement.resolve_caller(scope, user_id)
        if not caller.employed:
            await self._denials.record(
                self._postgres.get_session_factory(),
                DenialEntryDraft(caller_id=user_id, reason=DenialReasonType.NOT_EMPLOYED),
            )
            raise UnauthorizedError("Authentication required")
        return caller

    async def read_project(self, user_id: str, project_id: uuid.UUID) -> ProjectReadResult:
        caller = await self._employed_caller(user_id)
        session_factory = self._postgres.get_session_factory()
        async with session_factory() as session:
            project = await self._projects.get(session, project_id)
            if project is None:
                raise NotFoundError("Project not found")
            members = await self._memberships.list_for_projects(session, [project_id])
        detail = project.model_copy(update={"members": members[project_id]})
        tier = self._entitlement.tier_for(caller, [detail])[detail.id]
        if tier is not _REQUESTED_TIER:
            await self._denials.record(
                session_factory,
                DenialEntryDraft(
                    caller_id=user_id,
                    project_id=project_id,
                    requested_tier=_REQUESTED_TIER,
                    reason=DenialReasonType.ABOVE_TIER,
                ),
            )
        return ProjectReadResult(
            project=self._projection.project(detail, tier), version=detail.version
        )

    async def list_projects(self, user_id: str, *, limit: int, offset: int) -> ProjectPage:
        caller = await self._employed_caller(user_id)
        async with self._postgres.get_session_factory()() as session:
            projects = await self._projects.list_all(session, limit=limit, offset=offset)
            members = await self._memberships.list_for_projects(session, [p.id for p in projects])
        details = [p.model_copy(update={"members": members[p.id]}) for p in projects]
        tiers = self._entitlement.tier_for(caller, details)
        return ProjectPage(
            items=self._projection.project_many(details, tiers), limit=limit, offset=offset
        )
