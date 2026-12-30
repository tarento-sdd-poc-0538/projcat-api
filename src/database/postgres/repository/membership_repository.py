"""Membership persistence. Returns Pydantic models, never ORM rows."""

import uuid
from collections.abc import Sequence

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from src.database.postgres.schema.membership_schema import MembershipSchema
from src.models.project_models import MemberDetail


def _to_detail(row: MembershipSchema) -> MemberDetail:
    return MemberDetail(
        user_id=row.user_id,
        role=row.role,
        responsibilities=row.responsibilities,
        started_on=row.started_on,
        ended_on=row.ended_on,
        is_final_team=row.is_final_team,
    )


class MembershipRepository:
    async def add(self, session: AsyncSession, project_id: uuid.UUID, member: MemberDetail) -> None:
        session.add(MembershipSchema(project_id=project_id, **member.model_dump()))
        await session.flush()

    async def list_for_projects(
        self, session: AsyncSession, project_ids: Sequence[uuid.UUID]
    ) -> dict[uuid.UUID, list[MemberDetail]]:
        grouped: dict[uuid.UUID, list[MemberDetail]] = {pid: [] for pid in project_ids}
        if not project_ids:
            return grouped
        statement = (
            select(MembershipSchema)
            .where(MembershipSchema.project_id.in_(list(project_ids)))
            .order_by(MembershipSchema.id)
        )
        for row in await session.scalars(statement):
            grouped[row.project_id].append(_to_detail(row))
        return grouped
