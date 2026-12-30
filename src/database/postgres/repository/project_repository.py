"""Project persistence. Returns full-detail Pydantic models, never ORM rows."""

import uuid

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from src.database.postgres.schema.project_schema import ProjectSchema
from src.models.project_models import (
    DateMarkerType,
    ProjectDetail,
    ProjectStatusType,
    ReusableAsReferenceType,
)

# Members live in their own table; `ProjectDetail.members` is filled from MembershipRepository.
_COLUMNS = tuple(ProjectDetail.model_fields.keys() - {"members"})


def _to_detail(row: ProjectSchema) -> ProjectDetail:
    return ProjectDetail(
        id=row.id,
        name=row.name,
        client_name=row.client_name,
        client_descriptor=row.client_descriptor,
        is_confidential=row.is_confidential,
        domains=list(row.domains),
        industry=row.industry,
        tech_stack=list(row.tech_stack),
        start_date=row.start_date,
        start_date_marker=DateMarkerType(row.start_date_marker),
        status=ProjectStatusType(row.status),
        owner_id=row.owner_id,
        custodian_id=row.custodian_id,
        planned_end_date=row.planned_end_date,
        actual_end_date=row.actual_end_date,
        actual_end_date_marker=DateMarkerType(row.actual_end_date_marker),
        last_confirmed_on=row.last_confirmed_on,
        reusable_as_reference=(
            ReusableAsReferenceType(row.reusable_as_reference)
            if row.reusable_as_reference is not None
            else None
        ),
        architecture_summary=row.architecture_summary,
        contract_type=row.contract_type,
        contract_value_band=row.contract_value_band,
        billing_model=row.billing_model,
        commercial_contact=row.commercial_contact,
        version=row.version,
        is_back_filled=row.is_back_filled,
        handover_completed_at=row.handover_completed_at,
        last_edited_by=row.last_edited_by,
        last_edited_at=row.last_edited_at,
    )


class ProjectRepository:
    """Data access only. The caller's session carries the transaction (ADR-004)."""

    async def add(self, session: AsyncSession, project: ProjectDetail) -> ProjectDetail:
        values = project.model_dump(include=set(_COLUMNS))
        values["start_date_marker"] = project.start_date_marker.value
        values["actual_end_date_marker"] = project.actual_end_date_marker.value
        values["status"] = project.status.value
        if project.reusable_as_reference is not None:
            values["reusable_as_reference"] = project.reusable_as_reference.value
        row = ProjectSchema(**values)
        session.add(row)
        await session.flush()
        return _to_detail(row)

    async def get(self, session: AsyncSession, project_id: uuid.UUID) -> ProjectDetail | None:
        row = await session.get(ProjectSchema, project_id)
        return _to_detail(row) if row is not None else None

    async def list_all(
        self, session: AsyncSession, *, limit: int, offset: int
    ) -> list[ProjectDetail]:
        statement = select(ProjectSchema).order_by(ProjectSchema.name, ProjectSchema.id)
        rows = await session.scalars(statement.limit(limit).offset(offset))
        return [_to_detail(row) for row in rows]
