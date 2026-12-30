"""Project and membership repositories.

Fake-session cases run in `make test`. Postgres cases run only when PROJCAT_TEST_DATABASE_URL
points at a reachable database (each test gets its own throw-away schema); otherwise they skip.
"""

import os
import uuid
from collections.abc import AsyncIterator, Sequence
from datetime import date
from typing import cast

import pytest
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from src.database.postgres.repository.membership_repository import MembershipRepository
from src.database.postgres.repository.project_repository import ProjectRepository
from src.database.postgres.schema.base import postgres_metadata
from src.database.postgres.schema.membership_schema import MembershipSchema
from src.database.postgres.schema.project_schema import ProjectSchema
from src.models.project_models import (
    DateMarkerType,
    MemberDetail,
    ProjectDetail,
    ProjectStatusType,
    ReusableAsReferenceType,
)

_DATABASE_URL = os.environ.get("PROJCAT_TEST_DATABASE_URL")
requires_postgres = pytest.mark.skipif(
    _DATABASE_URL is None, reason="PROJCAT_TEST_DATABASE_URL not set (Postgres-only case)"
)


def _project(**overrides: object) -> ProjectDetail:
    values: dict[str, object] = {
        "id": uuid.uuid4(),
        "name": "SMOKE-Atlas",
        "client_name": "Real Client Ltd",
        "client_descriptor": "A large retailer",
        "is_confidential": True,
        "domains": ["retail", "payments"],
        "industry": "commerce",
        "tech_stack": ["python", "postgres"],
        "start_date": date(2025, 1, 6),
        "status": ProjectStatusType.ACTIVE,
        "owner_id": "emp-owner",
        "planned_end_date": date(2026, 6, 30),
        "reusable_as_reference": ReusableAsReferenceType.ASK_CLIENT,
        "contract_type": "T&M",
        "contract_value_band": "100k-500k",
        "is_back_filled": True,
    }
    values.update(overrides)
    return ProjectDetail.model_validate(values)


def _s(fake: "_FakeSession") -> AsyncSession:
    return cast(AsyncSession, fake)


class _FakeSession:
    def __init__(self, rows: Sequence[object] = ()) -> None:
        self.added: list[object] = []
        self.flushed = 0
        self.rows = list(rows)

    def add(self, row: object) -> None:
        self.added.append(row)

    async def flush(self) -> None:
        self.flushed += 1

    async def get(self, model: type[object], key: uuid.UUID) -> object | None:
        return next((r for r in self.rows if getattr(r, "id", None) == key), None)

    async def scalars(self, statement: object) -> list[object]:
        return self.rows


async def test_add_stores_a_row_and_returns_a_pydantic_model_not_an_orm_object() -> None:
    session = _FakeSession()
    project = _project()
    result = await ProjectRepository().add(_s(session), project)
    assert isinstance(result, ProjectDetail)
    assert not isinstance(result, ProjectSchema)
    assert isinstance(session.added[0], ProjectSchema)
    assert session.flushed == 1
    row = session.added[0]
    assert row.status == "active" and row.start_date_marker == "exact"
    assert result == project


async def test_get_maps_enums_and_markers_back() -> None:
    project = _project(
        status=ProjectStatusType.PAST,
        actual_end_date=date(2026, 1, 1),
        actual_end_date_marker=DateMarkerType.APPROXIMATE,
    )
    session = _FakeSession()
    await ProjectRepository().add(_s(session), project)
    session.rows = list(session.added)
    got = await ProjectRepository().get(_s(session), project.id)
    assert got is not None
    assert got.status is ProjectStatusType.PAST
    assert got.actual_end_date_marker is DateMarkerType.APPROXIMATE
    assert got.version == 1
    assert got.is_back_filled is True


async def test_get_missing_project_is_none() -> None:
    assert await ProjectRepository().get(_s(_FakeSession()), uuid.uuid4()) is None


async def test_list_for_projects_groups_members_by_project_and_keeps_empty_projects() -> None:
    first, second, empty = uuid.uuid4(), uuid.uuid4(), uuid.uuid4()
    rows = [
        MembershipSchema(
            project_id=first,
            user_id="a",
            role="dev",
            started_on=date(2025, 1, 1),
            is_final_team=False,
        ),
        MembershipSchema(
            project_id=second,
            user_id="b",
            role="qa",
            started_on=date(2025, 2, 1),
            is_final_team=True,
        ),
    ]
    grouped = await MembershipRepository().list_for_projects(
        _s(_FakeSession(rows)),
        [first, second, empty],
    )
    assert [m.user_id for m in grouped[first]] == ["a"]
    assert grouped[second][0].is_final_team is True
    assert grouped[empty] == []


async def test_list_for_no_projects_does_not_query() -> None:
    assert await MembershipRepository().list_for_projects(_s(_FakeSession()), []) == {}


@pytest.fixture
async def pg_session() -> AsyncIterator[AsyncSession]:
    assert _DATABASE_URL is not None
    schema = f"t_{uuid.uuid4().hex[:12]}"
    engine = create_async_engine(
        _DATABASE_URL, connect_args={"server_settings": {"search_path": schema}}
    )
    async with engine.begin() as conn:
        await conn.execute(text(f'CREATE SCHEMA "{schema}"'))
        await conn.run_sync(postgres_metadata.create_all)
    async with async_sessionmaker(engine, expire_on_commit=False)() as session:
        yield session
    async with engine.begin() as conn:
        await conn.execute(text(f'DROP SCHEMA "{schema}" CASCADE'))
    await engine.dispose()


@requires_postgres
async def test_postgres_create_and_read_a_project_with_members(pg_session: AsyncSession) -> None:
    project = _project()
    await ProjectRepository().add(pg_session, project)
    await MembershipRepository().add(
        pg_session,
        project.id,
        MemberDetail(user_id="emp-member", role="dev", started_on=date(2025, 2, 1)),
    )
    got = await ProjectRepository().get(pg_session, project.id)
    members = await MembershipRepository().list_for_projects(pg_session, [project.id])
    assert got == project
    assert [m.user_id for m in members[project.id]] == ["emp-member"]
    listed = await ProjectRepository().list_all(pg_session, limit=10, offset=0)
    assert [p.id for p in listed] == [project.id]
