"""The only constructor of tier response models (ADR-001).

Output type is exactly the type for the tier; higher-tier fields are structurally absent.
Masked-client substitution happens here and nowhere else (REQ-23).
"""

import uuid
from collections.abc import Mapping, Sequence

from src.business_services.base_business_service import BaseBusinessService
from src.models.project_models import (
    BasicProject,
    CommercialProject,
    ProjectDetail,
    TeamProject,
    TierProject,
    TierType,
)

_MASKED_CLIENT = "Confidential client"


class TierProjectionService(BaseBusinessService):
    def project(self, detail: ProjectDetail, tier: TierType) -> TierProject:
        """Validate the full record into the tier's own model; fields it lacks are dropped."""
        data = detail.model_dump()
        data["client"] = self._visible_client(detail)
        if tier is TierType.BASIC:
            return BasicProject.model_validate(data)
        if tier is TierType.TEAM:
            return TeamProject.model_validate(data)
        return CommercialProject.model_validate(data)

    def project_many(
        self, details: Sequence[ProjectDetail], tiers: Mapping[uuid.UUID, TierType]
    ) -> list[TierProject]:
        """List variant: every row goes through `project` with that row's own tier."""
        return [self.project(detail, tiers[detail.id]) for detail in details]

    def _visible_client(self, detail: ProjectDetail) -> str:
        if not detail.is_confidential:
            return detail.client_name
        if detail.client_descriptor:
            return detail.client_descriptor
        # REQ-22 forbids this state; never fall back to the real name.
        self.logger.warning("Confidential project has no descriptor", project_id=str(detail.id))
        return _MASKED_CLIENT
