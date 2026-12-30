"""Seed and teardown of synthetic `SMOKE-` data for live verify (CAP-02).

Writes through the service's own repositories, straight to Postgres (there is no write API in
W1). Audit rows are append-only by design, so teardown removes projects and memberships but the
seeded audit entry stays; it carries a `SMOKE-` subject.
"""

import asyncio
import uuid
from collections.abc import Awaitable
from contextlib import AbstractContextManager
from datetime import date
from pathlib import Path
from types import TracebackType
from typing import Self

from pydantic import BaseModel
from sqlalchemy import delete
from sqlalchemy.ext.asyncio import (
    AsyncEngine,
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)

from src.database.postgres.repository.audit_repository import AuditRepository
from src.database.postgres.repository.membership_repository import MembershipRepository
from src.database.postgres.repository.project_repository import ProjectRepository
from src.database.postgres.schema.membership_schema import MembershipSchema
from src.database.postgres.schema.project_schema import ProjectSchema
from src.models.audit_models import AuditEntryDraft, AuditEventType, AuditSnapshot
from src.models.project_models import MemberDetail, ProjectDetail, ProjectStatusType

SMOKE_PREFIX = "SMOKE-"


class SeedMember(BaseModel):
    user_id: str
    role: str


class SeedProject(BaseModel):
    key: str
    id: uuid.UUID
    name: str
    client_name: str
    client_descriptor: str | None
    is_confidential: bool
    owner_id: str
    industry: str
    domains: list[str]
    tech_stack: list[str]
    architecture_summary: str
    contract_type: str
    contract_value_band: str
    billing_model: str
    commercial_contact: str
    members: list[SeedMember]


class SeedAuditedChange(BaseModel):
    actor_id: str
    event_type: AuditEventType
    project_key: str
    subject: str


class SeedPack(BaseModel):
    team_sentinel: str
    commercial_sentinel: str
    real_client_name: str
    team_only_fields: list[str]
    commercial_only_fields: list[str]
    projects: list[SeedProject]
    audited_change: SeedAuditedChange

    def project(self, key: str) -> SeedProject:
        return next(p for p in self.projects if p.key == key)


def load_pack(path: Path) -> SeedPack:
    return SeedPack.model_validate_json(path.read_text())


def to_project_detail(seed: SeedProject) -> ProjectDetail:
    names = [seed.name, seed.client_name, seed.industry]
    if not all(n.startswith(SMOKE_PREFIX) for n in names):
        raise ValueError(f"seed project {seed.key} must use the {SMOKE_PREFIX} prefix")
    return ProjectDetail(
        id=seed.id,
        name=seed.name,
        client_name=seed.client_name,
        client_descriptor=seed.client_descriptor,
        is_confidential=seed.is_confidential,
        domains=seed.domains,
        industry=seed.industry,
        tech_stack=seed.tech_stack,
        start_date=date(2025, 1, 6),
        status=ProjectStatusType.ACTIVE,
        owner_id=seed.owner_id,
        architecture_summary=seed.architecture_summary,
        contract_type=seed.contract_type,
        contract_value_band=seed.contract_value_band,
        billing_model=seed.billing_model,
        commercial_contact=seed.commercial_contact,
    )


def to_member_detail(member: SeedMember) -> MemberDetail:
    return MemberDetail(user_id=member.user_id, role=member.role, started_on=date(2025, 2, 3))


class Seeder(AbstractContextManager["Seeder"]):
    """`with Seeder(url, pack) as seeder:` seeds on entry and tears down on exit."""

    def __init__(self, database_url: str, pack: SeedPack) -> None:
        self._url = database_url
        self._pack = pack

    def __enter__(self) -> Self:
        self._teardown()  # a previous interrupted run must not collide with fixed ids
        self._run(self._seed())
        return self

    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc: BaseException | None,
        tb: TracebackType | None,
    ) -> None:
        self._teardown()

    def set_member_present(self, project_key: str, user_id: str, present: bool) -> None:
        """Add or remove one membership; the next API request must reflect it (REQ-07)."""
        self._run(self._set_member(project_key, user_id, present))

    def _run(self, work: Awaitable[None]) -> None:
        async def runner() -> None:
            await work

        asyncio.run(runner())

    def _teardown(self) -> None:
        self._run(self._delete_smoke_rows())

    async def _with_session(self) -> tuple[async_sessionmaker[AsyncSession], AsyncEngine]:
        engine = create_async_engine(self._url)
        return async_sessionmaker(engine, expire_on_commit=False), engine

    async def _seed(self) -> None:
        maker, engine = await self._with_session()
        try:
            async with maker() as session, session.begin():
                for seed in self._pack.projects:
                    await ProjectRepository().add(session, to_project_detail(seed))
                    for member in seed.members:
                        await MembershipRepository().add(session, seed.id, to_member_detail(member))
                change = self._pack.audited_change
                await AuditRepository().append(
                    session,
                    AuditEntryDraft(
                        actor_id=change.actor_id,
                        event_type=change.event_type,
                        project_id=self._pack.project(change.project_key).id,
                        subject=change.subject,
                        before=AuditSnapshot(values={"contract_value_band": "SMOKE-before"}),
                        after=AuditSnapshot(values={"contract_value_band": "SMOKE-after"}),
                    ),
                )
        finally:
            await engine.dispose()

    async def _set_member(self, project_key: str, user_id: str, present: bool) -> None:
        maker, engine = await self._with_session()
        project = self._pack.project(project_key)
        try:
            async with maker() as session, session.begin():
                await session.execute(
                    delete(MembershipSchema).where(
                        MembershipSchema.project_id == project.id,
                        MembershipSchema.user_id == user_id,
                    )
                )
                if present:
                    member = next(m for m in project.members if m.user_id == user_id)
                    await MembershipRepository().add(session, project.id, to_member_detail(member))
        finally:
            await engine.dispose()

    async def _delete_smoke_rows(self) -> None:
        maker, engine = await self._with_session()
        try:
            async with maker() as session, session.begin():
                ids = [p.id for p in self._pack.projects]
                await session.execute(
                    delete(MembershipSchema).where(MembershipSchema.project_id.in_(ids))
                )
                await session.execute(delete(ProjectSchema).where(ProjectSchema.id.in_(ids)))
        finally:
            await engine.dispose()
