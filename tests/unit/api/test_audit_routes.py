"""Admin-only audit read: filters, paging, 403 + denial for non-admins, no write methods."""

import time
import uuid
from collections.abc import AsyncGenerator, Iterator
from contextlib import AbstractAsyncContextManager, asynccontextmanager
from datetime import UTC, datetime
from pathlib import Path
from typing import cast

import jwt
import pytest
from fastapi.testclient import TestClient
from injector import Binder, Module
from sqlalchemy.ext.asyncio import AsyncSession

from src.app import create_app
from src.database.postgres.repository.audit_repository import AuditRepository
from src.database.postgres.repository.denial_repository import DenialRepository
from src.infra_services.postgres_service import PostgresService, PostgresSessionFactory
from src.models.audit_models import (
    AuditEntry,
    AuditEventType,
    AuditQuery,
    AuditSnapshot,
    DenialEntryDraft,
)
from tests.conftest import FakeDatabaseModule, FakePostgresService, TestKeyPair

_PROJECT = uuid.UUID("00000000-0000-0000-0000-0000000000aa")


def _entry(
    entry_id: int, actor: str, event: AuditEventType, project: uuid.UUID | None
) -> AuditEntry:
    return AuditEntry(
        id=entry_id,
        occurred_at=datetime(2026, 1, entry_id, tzinfo=UTC),
        actor_id=actor,
        event_type=event,
        project_id=project,
        subject="contract_value_band",
        before=AuditSnapshot(values={"band": "a"}),
        after=AuditSnapshot(values={"band": "b"}),
    )


class _Store:
    def __init__(self) -> None:
        self.entries = [
            _entry(1, "emp-owner", AuditEventType.COMMERCIAL_FIELD_CHANGE, _PROJECT),
            _entry(2, "emp-admin", AuditEventType.OWNER_REASSIGNMENT, _PROJECT),
            _entry(3, "emp-admin", AuditEventType.LEADERSHIP_GRANT, None),
        ]
        self.denials: list[DenialEntryDraft] = []


class _FakeAudit(AuditRepository):
    def __init__(self, store: _Store) -> None:
        self._store = store

    async def list_entries(self, session: AsyncSession, query: AuditQuery) -> list[AuditEntry]:
        rows = [
            e
            for e in self._store.entries
            if (query.project_id is None or e.project_id == query.project_id)
            and (query.event_type is None or e.event_type is query.event_type)
            and (query.actor_id is None or e.actor_id == query.actor_id)
            and (query.occurred_from is None or e.occurred_at >= query.occurred_from)
            and (query.occurred_to is None or e.occurred_at <= query.occurred_to)
        ]
        rows.sort(key=lambda e: e.id, reverse=True)
        return rows[query.offset : query.offset + query.limit]


class _FakeDenials(DenialRepository):
    def __init__(self, store: _Store) -> None:
        self._store = store

    async def record(
        self, session_factory: PostgresSessionFactory, draft: DenialEntryDraft
    ) -> bool:
        self._store.denials.append(draft)
        return True


class _FakePostgres(FakePostgresService):
    def get_session_factory(self) -> PostgresSessionFactory:
        @asynccontextmanager
        async def scope() -> AsyncGenerator[AsyncSession]:
            yield cast(AsyncSession, object())

        def factory() -> AbstractAsyncContextManager[AsyncSession]:
            return scope()

        return factory


class _TestModule(Module):
    def __init__(self, store: _Store) -> None:
        self._store = store

    def configure(self, binder: Binder) -> None:
        binder.bind(PostgresService, to=_FakePostgres)
        binder.bind(AuditRepository, to=_FakeAudit(self._store))
        binder.bind(DenialRepository, to=_FakeDenials(self._store))


@pytest.fixture
def store() -> _Store:
    return _Store()


@pytest.fixture
def client(app_env: Path, store: _Store) -> Iterator[TestClient]:
    app = create_app(extra_modules=[FakeDatabaseModule(), _TestModule(store)])
    with TestClient(app) as test_client:
        yield test_client


def _auth(key_pair: TestKeyPair, user_id: str) -> dict[str, str]:
    token = jwt.encode(
        {"user_id": user_id, "exp": int(time.time()) + 300}, key_pair.private_pem, "RS256"
    )
    return {"Authorization": f"Bearer {token}"}


def _ids(response_json: dict[str, object]) -> list[int]:
    items = cast(list[dict[str, int]], response_json["items"])
    return [item["id"] for item in items]


def test_admin_reads_entries_newest_first_with_actor_time_event_project(
    client: TestClient, key_pair: TestKeyPair
) -> None:
    response = client.get("/api/v1/audit-entries", headers=_auth(key_pair, "emp-admin"))
    assert response.status_code == 200
    page = response.json()
    assert _ids(page) == [3, 2, 1]
    first = page["items"][2]
    assert first["actor_id"] == "emp-owner"
    assert first["event_type"] == "commercial_field_change"
    assert first["project_id"] == str(_PROJECT)
    assert first["occurred_at"].startswith("2026-01-01")
    assert first["before"] == {"values": {"band": "a"}}


@pytest.mark.parametrize(
    ("query", "expected"),
    [
        (f"project_id={_PROJECT}", [2, 1]),
        ("event_type=leadership_grant", [3]),
        ("actor_id=emp-admin", [3, 2]),
        ("occurred_from=2026-01-02T00:00:00Z&occurred_to=2026-01-02T23:59:59Z", [2]),
        ("limit=1", [3]),
        ("limit=1&offset=1", [2]),
    ],
)
def test_filters_and_paging(
    client: TestClient, key_pair: TestKeyPair, query: str, expected: list[int]
) -> None:
    response = client.get(f"/api/v1/audit-entries?{query}", headers=_auth(key_pair, "emp-admin"))
    assert response.status_code == 200
    assert _ids(response.json()) == expected


def test_non_admin_gets_403_no_entries_and_a_denial_entry(
    client: TestClient, store: _Store, key_pair: TestKeyPair
) -> None:
    response = client.get("/api/v1/audit-entries", headers=_auth(key_pair, "emp-owner"))
    assert response.status_code == 403
    assert response.json()["error"]["code"] == "FORBIDDEN"
    assert "items" not in response.text
    assert [(d.caller_id, d.reason.value) for d in store.denials] == [("emp-owner", "not_admin")]


def test_leadership_without_admin_is_not_enough(client: TestClient, key_pair: TestKeyPair) -> None:
    response = client.get("/api/v1/audit-entries", headers=_auth(key_pair, "emp-leader"))
    assert response.status_code == 403


def test_exited_caller_gets_401_and_a_denial_entry(
    client: TestClient, store: _Store, key_pair: TestKeyPair
) -> None:
    response = client.get("/api/v1/audit-entries", headers=_auth(key_pair, "emp-exited"))
    assert response.status_code == 401
    assert [d.reason.value for d in store.denials] == ["not_employed"]


def test_invalid_filter_is_rejected(client: TestClient, key_pair: TestKeyPair) -> None:
    response = client.get(
        "/api/v1/audit-entries?event_type=made_up", headers=_auth(key_pair, "emp-admin")
    )
    assert response.status_code == 422


def test_no_route_can_edit_or_delete_an_audit_entry(app_env: Path) -> None:
    app = create_app(extra_modules=[FakeDatabaseModule()])
    operations = app.openapi()["paths"]["/api/v1/audit-entries"]
    assert set(operations) == {"get"}
