"""Record read and list routes: tier per caller, denial entries, fail closed, ETag."""

import json
import os
import time
import uuid
from collections.abc import AsyncGenerator, Iterator, Sequence
from contextlib import AbstractAsyncContextManager, asynccontextmanager
from datetime import date
from pathlib import Path
from typing import cast

import jwt
import pytest
from fastapi.testclient import TestClient
from injector import Binder, Module
from sqlalchemy.ext.asyncio import AsyncSession

from src.app import create_app
from src.database.postgres.repository.denial_repository import DenialRepository
from src.database.postgres.repository.membership_repository import MembershipRepository
from src.database.postgres.repository.project_repository import ProjectRepository
from src.infra_services.postgres_service import PostgresService, PostgresSessionFactory
from src.logging.setup_logging import get_logger
from src.models.audit_models import DenialEntryDraft
from src.models.project_models import MemberDetail, ProjectDetail, ProjectStatusType
from tests.conftest import FakeDatabaseModule, FakePostgresService, TestKeyPair
from tests.unit.business_services.test_tier_projection import (
    BASIC_FIELDS,
    COMMERCIAL_ONLY_FIELDS,
    TEAM_ONLY_FIELDS,
)

_REAL_CLIENT = "Realco Industries"
_DESCRIPTOR = "A large industrial client"
_P1 = uuid.UUID("00000000-0000-0000-0000-000000000001")
_P2 = uuid.UUID("00000000-0000-0000-0000-000000000002")
_TEAM_FIELDS = BASIC_FIELDS | TEAM_ONLY_FIELDS
_ALL_FIELDS = _TEAM_FIELDS | COMMERCIAL_ONLY_FIELDS


def _project(project_id: uuid.UUID, name: str, *, confidential: bool) -> ProjectDetail:
    return ProjectDetail(
        id=project_id,
        name=name,
        client_name=_REAL_CLIENT,
        client_descriptor=_DESCRIPTOR,
        is_confidential=confidential,
        industry="industrial",
        status=ProjectStatusType.ACTIVE,
        owner_id="emp-owner",
        start_date=date(2025, 1, 1),
        architecture_summary="TEAM-SECRET",
        contract_value_band="COMMERCIAL-SECRET",
        version=3,
    )


class _Store:
    def __init__(self) -> None:
        self.projects = {
            _P1: _project(_P1, "SMOKE-One", confidential=True),
            _P2: _project(_P2, "SMOKE-Two", confidential=False),
        }
        self.members: dict[uuid.UUID, list[MemberDetail]] = {
            _P1: [MemberDetail(user_id="emp-member", role="dev", started_on=date(2025, 2, 1))],
            _P2: [],
        }
        self.denials: list[DenialEntryDraft] = []
        self.denial_write_ok = True
        self.repo_calls = 0


class _FakeProjects(ProjectRepository):
    def __init__(self, store: _Store) -> None:
        self._store = store

    async def get(self, session: AsyncSession, project_id: uuid.UUID) -> ProjectDetail | None:
        self._store.repo_calls += 1
        return self._store.projects.get(project_id)

    async def list_all(
        self, session: AsyncSession, *, limit: int, offset: int
    ) -> list[ProjectDetail]:
        self._store.repo_calls += 1
        return sorted(self._store.projects.values(), key=lambda p: p.name)[offset : offset + limit]


class _FakeMembers(MembershipRepository):
    def __init__(self, store: _Store) -> None:
        self._store = store

    async def list_for_projects(
        self, session: AsyncSession, project_ids: Sequence[uuid.UUID]
    ) -> dict[uuid.UUID, list[MemberDetail]]:
        return {pid: list(self._store.members[pid]) for pid in project_ids}


class _FakeDenials(DenialRepository):
    def __init__(self, store: _Store) -> None:
        self._store = store

    async def record(
        self, session_factory: PostgresSessionFactory, draft: DenialEntryDraft
    ) -> bool:
        if not self._store.denial_write_ok:
            get_logger().error("Denial entry could not be written", event_type="denial")
            return False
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
        binder.bind(ProjectRepository, to=_FakeProjects(self._store))
        binder.bind(MembershipRepository, to=_FakeMembers(self._store))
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


def test_basic_only_caller_gets_basic_fields_and_one_denial_entry(
    client: TestClient, store: _Store, key_pair: TestKeyPair
) -> None:
    response = client.get(f"/api/v1/projects/{_P1}", headers=_auth(key_pair, "emp-basic"))
    assert response.status_code == 200
    body = response.json()
    assert set(body) == BASIC_FIELDS
    assert body["client"] == _DESCRIPTOR
    assert _REAL_CLIENT not in response.text
    assert "TEAM-SECRET" not in response.text and "COMMERCIAL-SECRET" not in response.text
    assert len(store.denials) == 1
    denial = store.denials[0]
    assert (denial.caller_id, denial.project_id) == ("emp-basic", _P1)
    assert denial.requested_tier is not None and denial.requested_tier.value == "commercial"
    assert denial.reason.value == "above_tier"


def test_response_etag_carries_the_project_version(
    client: TestClient, key_pair: TestKeyPair
) -> None:
    response = client.get(f"/api/v1/projects/{_P1}", headers=_auth(key_pair, "emp-basic"))
    assert response.headers["ETag"] == '"3"'


@pytest.mark.parametrize(
    ("user_id", "expected_fields", "denials"),
    [
        ("emp-member", _TEAM_FIELDS, 1),
        ("emp-admin", _TEAM_FIELDS, 1),
        ("emp-owner", _ALL_FIELDS, 0),
        ("emp-leader", _ALL_FIELDS, 0),
    ],
)
def test_each_caller_class_gets_exactly_its_tier(
    client: TestClient,
    store: _Store,
    key_pair: TestKeyPair,
    user_id: str,
    expected_fields: set[str],
    denials: int,
) -> None:
    response = client.get(f"/api/v1/projects/{_P1}", headers=_auth(key_pair, user_id))
    assert response.status_code == 200
    assert set(response.json()) == expected_fields
    assert len(store.denials) == denials


def test_exited_caller_gets_401_no_data_and_a_denial_entry(
    client: TestClient, store: _Store, key_pair: TestKeyPair
) -> None:
    response = client.get(f"/api/v1/projects/{_P1}", headers=_auth(key_pair, "emp-exited"))
    assert response.status_code == 401
    assert response.json() == {
        "error": {"code": "UNAUTHORIZED", "message": "Authentication required"}
    }
    assert store.repo_calls == 0
    assert [(d.caller_id, d.reason.value, d.project_id) for d in store.denials] == [
        ("emp-exited", "not_employed", None)
    ]


def test_unknown_caller_is_denied_like_an_exited_one(
    client: TestClient, store: _Store, key_pair: TestKeyPair
) -> None:
    response = client.get("/api/v1/projects", headers=_auth(key_pair, "emp-nobody"))
    assert response.status_code == 401
    assert store.repo_calls == 0


def test_directory_failure_denies_with_no_data_and_logs_error(
    client: TestClient, store: _Store, key_pair: TestKeyPair
) -> None:
    lines: list[str] = []

    def sink(message: object) -> None:
        lines.append(str(message))

    sink_id = get_logger().add(sink, level="ERROR")
    try:
        Path(os.environ["APP_DIRECTORY_USERS_PATH"]).write_text("{not json")
        response = client.get(f"/api/v1/projects/{_P1}", headers=_auth(key_pair, "emp-owner"))
    finally:
        get_logger().remove(sink_id)
    assert response.status_code == 503
    assert response.json()["error"]["code"] == "DIRECTORY_UNAVAILABLE"
    assert store.repo_calls == 0
    assert "SMOKE" not in response.text and _REAL_CLIENT not in response.text
    assert any("Directory lookup failed" in line for line in lines)


def test_exited_state_applies_on_the_next_request(
    client: TestClient, key_pair: TestKeyPair
) -> None:
    headers = _auth(key_pair, "emp-member")
    assert client.get(f"/api/v1/projects/{_P1}", headers=headers).status_code == 200
    path = Path(os.environ["APP_DIRECTORY_USERS_PATH"])
    users = json.loads(path.read_text())
    for user in users["users"]:
        if user["user_id"] == "emp-member":
            user["employed"] = False
    path.write_text(json.dumps(users))
    assert client.get(f"/api/v1/projects/{_P1}", headers=headers).status_code == 401


def test_membership_change_shows_on_the_next_request(
    client: TestClient, store: _Store, key_pair: TestKeyPair
) -> None:
    headers = _auth(key_pair, "emp-member")
    assert set(client.get(f"/api/v1/projects/{_P1}", headers=headers).json()) == _TEAM_FIELDS
    store.members[_P1] = []
    assert set(client.get(f"/api/v1/projects/{_P1}", headers=headers).json()) == BASIC_FIELDS


def test_list_projects_each_row_at_its_own_tier_without_denial_entries(
    client: TestClient, store: _Store, key_pair: TestKeyPair
) -> None:
    response = client.get("/api/v1/projects", headers=_auth(key_pair, "emp-member"))
    assert response.status_code == 200
    page = response.json()
    by_name = {item["name"]: item for item in page["items"]}
    assert set(by_name["SMOKE-One"]) == _TEAM_FIELDS  # member project
    assert set(by_name["SMOKE-Two"]) == BASIC_FIELDS  # not a member
    assert (page["limit"], page["offset"]) == (50, 0)
    assert store.denials == []


def test_list_for_basic_only_caller_leaks_nothing_above_basic(
    client: TestClient, key_pair: TestKeyPair
) -> None:
    response = client.get("/api/v1/projects", headers=_auth(key_pair, "emp-basic"))
    items = {item["name"]: item for item in response.json()["items"]}
    assert all(set(item) == BASIC_FIELDS for item in items.values())
    assert items["SMOKE-One"]["client"] == _DESCRIPTOR  # confidential: descriptor only
    assert all("client_name" not in item for item in items.values())
    assert "TEAM-SECRET" not in response.text and "COMMERCIAL-SECRET" not in response.text


def test_list_paging_parameters_are_validated(client: TestClient, key_pair: TestKeyPair) -> None:
    response = client.get("/api/v1/projects?limit=0", headers=_auth(key_pair, "emp-basic"))
    assert response.status_code == 422


def test_unknown_project_is_404(client: TestClient, key_pair: TestKeyPair) -> None:
    response = client.get(f"/api/v1/projects/{uuid.uuid4()}", headers=_auth(key_pair, "emp-basic"))
    assert response.status_code == 404
    assert response.json()["error"]["code"] == "NOT_FOUND"


def test_failed_denial_write_leaves_the_response_unchanged(
    client: TestClient, store: _Store, key_pair: TestKeyPair
) -> None:
    store.denial_write_ok = False
    response = client.get(f"/api/v1/projects/{_P1}", headers=_auth(key_pair, "emp-basic"))
    assert response.status_code == 200
    assert set(response.json()) == BASIC_FIELDS


def test_no_token_is_denied_at_the_edge(client: TestClient) -> None:
    assert client.get(f"/api/v1/projects/{_P1}").status_code == 401
