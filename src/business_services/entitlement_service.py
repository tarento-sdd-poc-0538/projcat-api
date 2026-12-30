"""Per-project tier from membership, ownership, leadership, admin flag and approval state.

Evaluated on every request (REQ-07). Nothing is cached across requests; directory lookups are
memoised only inside the caller's `DirectoryRequestScope` (ADR-003).
"""

import uuid
from collections.abc import Collection, Sequence

from injector import inject

from src.business_services.base_business_service import BaseBusinessService
from src.exceptions.base_exceptions import UnauthorizedError
from src.infra_services.directory_client_service import (
    DirectoryClientService,
    DirectoryRequestScope,
)
from src.models.entitlement_models import CallerState
from src.models.project_models import ProjectDetail, ProjectStatusType, TierType


class EntitlementService(BaseBusinessService):
    @inject
    def __init__(self, directory: DirectoryClientService) -> None:
        super().__init__()
        self._directory = directory

    def open_directory_scope(self) -> DirectoryRequestScope:
        """One scope per request: the memo lives and dies with it."""
        return self._directory.open_request_scope()

    async def resolve_caller(self, scope: DirectoryRequestScope, user_id: str) -> CallerState:
        """Directory state for `user_id`. Raises `DirectoryUnavailableError` (fail closed)."""
        entry = await scope.resolve_caller(user_id)
        if entry is None:
            return CallerState(user_id=user_id, employed=False)
        return CallerState(
            user_id=entry.user_id,
            display_name=entry.display_name,
            employed=entry.employed,
            is_admin=entry.is_admin,
            is_leadership=entry.is_leadership,
        )

    def tier_for(
        self,
        caller: CallerState,
        projects: Sequence[ProjectDetail],
        commercial_approved: Collection[uuid.UUID] = frozenset(),
    ) -> dict[uuid.UUID, TierType]:
        """Highest tier the caller holds on each project.

        `commercial_approved` lists projects where leadership approved an admin owner/custodian
        (REQ-29). The approval store arrives in W5, so W1 callers pass nothing.
        """
        if not caller.employed:
            raise UnauthorizedError("Authentication required")  # exited/unknown never get a tier
        return {p.id: self._tier(caller, p, p.id in commercial_approved) for p in projects}

    @staticmethod
    def _tier(caller: CallerState, project: ProjectDetail, approved: bool) -> TierType:
        if caller.is_leadership:
            return TierType.COMMERCIAL
        if caller.user_id in (project.owner_id, project.custodian_id):
            if caller.is_admin and not approved:
                return TierType.TEAM  # admin owner/custodian without leadership (REQ-29)
            return TierType.COMMERCIAL
        if caller.is_admin:
            return TierType.TEAM
        for member in project.members:
            if member.user_id != caller.user_id:
                continue
            if project.status is ProjectStatusType.ACTIVE and member.ended_on is None:
                return TierType.TEAM
            if project.status is ProjectStatusType.PAST and member.is_final_team:
                return TierType.TEAM
        return TierType.BASIC
