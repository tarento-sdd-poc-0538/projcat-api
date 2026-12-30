"""The verify_access probe logic itself, run in-process (the live run is human-owned)."""

import time
import uuid
from collections.abc import AsyncGenerator, Sequence
from contextlib import AbstractAsyncContextManager, asynccontextmanager
from datetime import UTC, datetime
from pathlib import Path
from typing import cast

import jwt
import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from injector import Binder, Module
from sqlalchemy.ext.asyncio import AsyncSession

from src.app import create_app
from src.business_services.tier_projection_service import TierProjectionService
from src.database.postgres.repository.audit_repository import AuditRepository
from src.database.postgres.repository.denial_repository import DenialRepository
from src.database.postgres.repository.membership_repository import MembershipRepository
from src.database.postgres.repository.project_repository import ProjectRepository
from src.infra_services.postgres_service import PostgresService, PostgresSessionFactory
from src.models.audit_models import AuditEntry, AuditQuery, DenialEntryDraft
from src.models.project_models import MemberDetail, ProjectDetail, TierProject, TierType
from tests._helpers.seed import load_pack, to_member_detail, to_project_detail
from tests._helpers.tokens import build_tampered_token
from tests.conftest import FakeDatabaseModule, FakePostgresService, TestKeyPair, build_app
from tests.verify.verify_access import (
    IdentityNames,
    IdentityPack,
    run_all,
    run_tier_scenarios,
)

_PACK = IdentityPack.model_validate_json(
    Path("tests/fixtures/cap-02-access/identities.example.json").read_text()
)


def test_probes_pass_against_the_real_edge(app_env: Path) -> None:
    with TestClient(build_app()) as client:
        assert run_all(client, _PACK) == 0


def test_probes_fail_when_a_denied_call_returns_data(app_env: Path, capsys: object) -> None:
    leaky = FastAPI()

    @leaky.get("/api/v1/projects")
    async def projects() -> dict[str, list[str]]:
        return {"projects": ["x"]}

    with TestClient(leaky) as client:
        assert run_all(client, _PACK) == 1


def test_tampered_token_has_jwt_shape() -> None:
    token = build_tampered_token("u-1")
    assert token.count(".") == 2


# --- W1 tier scenarios, run in-process against the real app with in-memory repositories --------

_SEED_PACK = load_pack(Path("tests/fixtures/cap-02-access/seed_projects.json"))


class _World:
    def __init__(self) -> None:
        self.projects = {p.id: to_project_detail(p) for p in _SEED_PACK.projects}
        self.members = {p.id: [to_member_detail(m) for m in p.members] for p in _SEED_PACK.projects}
        change = _SEED_PACK.audited_change
        self.entries = [
            AuditEntry(
                id=1,
                occurred_at=datetime(2026, 1, 1, tzinfo=UTC),
                actor_id=change.actor_id,
                event_type=change.event_type,
                project_id=_SEED_PACK.project(change.project_key).id,
                subject=change.subject,
            )
        ]

    def set_member_present(self, project_key: str, user_id: str, present: bool) -> None:
        project = _SEED_PACK.project(project_key)
        kept = [m for m in self.members[project.id] if m.user_id != user_id]
        if present:
            kept += [to_member_detail(m) for m in project.members if m.user_id == user_id]
        self.members[project.id] = kept


class _Projects(ProjectRepository):
    def __init__(self, world: _World) -> None:
        self._w = world

    async def get(self, session: AsyncSession, project_id: uuid.UUID) -> ProjectDetail | None:
        return self._w.projects.get(project_id)

    async def list_all(
        self, session: AsyncSession, *, limit: int, offset: int
    ) -> list[ProjectDetail]:
        return list(self._w.projects.values())[offset : offset + limit]


class _Members(MembershipRepository):
    def __init__(self, world: _World) -> None:
        self._w = world

    async def list_for_projects(
        self, session: AsyncSession, project_ids: Sequence[uuid.UUID]
    ) -> dict[uuid.UUID, list[MemberDetail]]:
        return {pid: list(self._w.members[pid]) for pid in project_ids}


class _Audit(AuditRepository):
    def __init__(self, world: _World) -> None:
        self._w = world

    async def list_entries(self, session: AsyncSession, query: AuditQuery) -> list[AuditEntry]:
        return [e for e in self._w.entries if query.project_id in (None, e.project_id)]


class _Denials(DenialRepository):
    async def record(
        self, session_factory: PostgresSessionFactory, draft: DenialEntryDraft
    ) -> bool:
        return True


class _Postgres(FakePostgresService):
    def get_session_factory(self) -> PostgresSessionFactory:
        @asynccontextmanager
        async def scope() -> AsyncGenerator[AsyncSession]:
            yield cast(AsyncSession, object())

        def factory() -> AbstractAsyncContextManager[AsyncSession]:
            return scope()

        return factory


class _WorldModule(Module):
    def __init__(self, world: _World) -> None:
        self._w = world

    def configure(self, binder: Binder) -> None:
        binder.bind(PostgresService, to=_Postgres)
        binder.bind(ProjectRepository, to=_Projects(self._w))
        binder.bind(MembershipRepository, to=_Members(self._w))
        binder.bind(AuditRepository, to=_Audit(self._w))
        binder.bind(DenialRepository, to=_Denials())


class _KeyTokens:
    def __init__(self, private_pem: bytes) -> None:
        self._pem = private_pem

    def token_for(self, user_id: str) -> str:
        claims = {"user_id": user_id, "exp": int(time.time()) + 300}
        return jwt.encode(claims, self._pem, "RS256")


def _scenarios(world: _World, key_pair: TestKeyPair) -> int:
    names = IdentityNames(
        basic="emp-basic", member="emp-member", admin="emp-admin", exited="emp-exited"
    )
    app = create_app(extra_modules=[FakeDatabaseModule(), _WorldModule(world)])
    with TestClient(app) as client:
        return run_tier_scenarios(
            client, _KeyTokens(key_pair.private_pem), names, _SEED_PACK, world
        )


def test_tier_scenarios_pass_against_the_real_app(app_env: Path, key_pair: TestKeyPair) -> None:
    assert _scenarios(_World(), key_pair) == 0


def test_tier_scenarios_fail_when_a_basic_caller_would_receive_commercial_content(
    app_env: Path, key_pair: TestKeyPair, monkeypatch: pytest.MonkeyPatch
) -> None:
    original = TierProjectionService.project

    def leaky(self: TierProjectionService, detail: ProjectDetail, tier: TierType) -> TierProject:
        return original(self, detail, TierType.COMMERCIAL)

    monkeypatch.setattr(TierProjectionService, "project", leaky)
    assert _scenarios(_World(), key_pair) == 1
