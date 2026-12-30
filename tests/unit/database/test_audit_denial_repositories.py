"""Audit and denial repositories.

Fake-session cases run in `make test`. Postgres cases (privilege/append-only, round trip) run only
when PROJCAT_TEST_DATABASE_URL points at a reachable database; otherwise they skip.
"""

import os
import uuid
from collections.abc import AsyncGenerator, AsyncIterator, Iterator
from contextlib import AbstractAsyncContextManager, asynccontextmanager
from datetime import UTC, datetime, timedelta
from typing import cast

import pytest
from sqlalchemy import text
from sqlalchemy.exc import DBAPIError, OperationalError
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from src.database.postgres.repository.audit_repository import AuditRepository
from src.database.postgres.repository.denial_repository import DenialRepository
from src.database.postgres.schema.audit_schema import AuditLogSchema, DenialLogSchema
from src.database.postgres.schema.base import postgres_metadata
from src.exceptions.audit_exceptions import AuditWriteError
from src.infra_services.postgres_service import PostgresSessionFactory
from src.logging.setup_logging import get_logger
from src.models.audit_models import (
    AuditEntryDraft,
    AuditEventType,
    AuditQuery,
    AuditSnapshot,
    DenialEntryDraft,
    DenialReasonType,
)
from src.models.project_models import TierType

_DATABASE_URL = os.environ.get("PROJCAT_TEST_DATABASE_URL")
requires_postgres = pytest.mark.skipif(
    _DATABASE_URL is None, reason="PROJCAT_TEST_DATABASE_URL not set (Postgres-only case)"
)

_DRAFT = AuditEntryDraft(
    actor_id="emp-admin",
    event_type=AuditEventType.COMMERCIAL_FIELD_CHANGE,
    project_id=uuid.uuid4(),
    subject="contract_value_band",
    before=AuditSnapshot(values={"contract_value_band": "100k-500k"}),
    after=AuditSnapshot(values={"contract_value_band": "500k-1m"}),
)


class _FailingFlushSession:
    def add(self, row: object) -> None:
        return None

    async def flush(self) -> None:
        raise OperationalError("INSERT", {}, OSError("disk full"))


class _Scope:
    """Mirrors PostgresService.get_session_factory(): commit on clean exit, rollback on error."""

    def __init__(self, log: list[str], session: object) -> None:
        self._log = log
        self._session = session

    async def __aenter__(self) -> object:
        return self._session

    async def __aexit__(self, exc_type: object, exc: object, tb: object) -> None:
        self._log.append("rollback" if exc_type else "commit")


async def test_audit_append_failure_raises_typed_error_and_rolls_the_business_write_back() -> None:
    log: list[str] = []
    scope = _Scope(log, _FailingFlushSession())
    with pytest.raises(AuditWriteError) as info:
        async with scope as session:
            log.append("business-write")
            await AuditRepository().append(cast(AsyncSession, session), _DRAFT)
    assert info.value.code == "AUDIT_WRITE_FAILED"
    assert log == ["business-write", "rollback"]


@pytest.fixture
def error_lines() -> Iterator[list[str]]:
    lines: list[str] = []

    def sink(message: object) -> None:
        lines.append(str(message))

    sink_id = get_logger().add(sink, level="ERROR")
    yield lines
    get_logger().remove(sink_id)


class _FailingFactory:
    def __call__(self) -> AbstractAsyncContextManager[AsyncSession]:
        @asynccontextmanager
        async def scope() -> AsyncGenerator[AsyncSession]:
            raise OperationalError("INSERT", {}, OSError("refused"))
            yield  # pragma: no cover

        return scope()


class _RecordingSession:
    def __init__(self) -> None:
        self.added: list[object] = []

    def add(self, row: object) -> None:
        self.added.append(row)


class _RecordingFactory:
    def __init__(self) -> None:
        self.session = _RecordingSession()

    def __call__(self) -> AbstractAsyncContextManager[AsyncSession]:
        session = self.session

        @asynccontextmanager
        async def scope() -> AsyncGenerator[AsyncSession]:
            yield cast(AsyncSession, session)

        return scope()


_DENIAL = DenialEntryDraft(
    caller_id="emp-basic",
    project_id=uuid.uuid4(),
    requested_tier=TierType.TEAM,
    reason=DenialReasonType.ABOVE_TIER,
)


async def test_failed_denial_write_logs_error_and_does_not_raise(error_lines: list[str]) -> None:
    factory: PostgresSessionFactory = _FailingFactory()
    assert await DenialRepository().record(factory, _DENIAL) is False
    assert any("Denial entry could not be written" in line for line in error_lines)


async def test_denial_is_written_through_the_given_factory() -> None:
    factory = _RecordingFactory()
    assert await DenialRepository().record(factory, _DENIAL) is True
    row = factory.session.added[0]
    assert isinstance(row, DenialLogSchema)
    assert (row.caller_id, row.requested_tier, row.reason) == ("emp-basic", "team", "above_tier")


@pytest.fixture
async def pg_engine_and_schema() -> AsyncIterator[tuple[AsyncSession, str]]:
    assert _DATABASE_URL is not None
    schema = f"t_{uuid.uuid4().hex[:12]}"
    engine = create_async_engine(
        _DATABASE_URL, connect_args={"server_settings": {"search_path": schema}}
    )
    async with engine.begin() as conn:
        await conn.execute(text(f'CREATE SCHEMA "{schema}"'))
        await conn.run_sync(postgres_metadata.create_all)
    async with async_sessionmaker(engine, expire_on_commit=False)() as session:
        yield session, schema
    async with engine.begin() as conn:
        await conn.execute(text(f'DROP SCHEMA "{schema}" CASCADE'))
    await engine.dispose()


@requires_postgres
async def test_postgres_append_then_read_with_filters(
    pg_engine_and_schema: tuple[AsyncSession, str],
) -> None:
    session, _ = pg_engine_and_schema
    entry = await AuditRepository().append(session, _DRAFT)
    assert entry.id >= 1 and entry.after == _DRAFT.after
    now = datetime.now(UTC)
    by_project = await AuditRepository().list_entries(
        session, AuditQuery(project_id=_DRAFT.project_id)
    )
    assert [e.id for e in by_project] == [entry.id]
    other_actor = await AuditRepository().list_entries(session, AuditQuery(actor_id="someone"))
    assert other_actor == []
    in_window = await AuditRepository().list_entries(
        session,
        AuditQuery(
            event_type=AuditEventType.COMMERCIAL_FIELD_CHANGE,
            occurred_from=now - timedelta(minutes=5),
            occurred_to=now + timedelta(minutes=5),
        ),
    )
    assert len(in_window) == 1


@requires_postgres
@pytest.mark.parametrize(
    "statement",
    ["UPDATE audit_log SET actor_id = 'x'", "DELETE FROM audit_log", "TRUNCATE audit_log"],
)
async def test_postgres_audit_table_rejects_update_delete_truncate(
    pg_engine_and_schema: tuple[AsyncSession, str], statement: str
) -> None:
    session, _ = pg_engine_and_schema
    await AuditRepository().append(session, _DRAFT)
    with pytest.raises(DBAPIError, match="append-only"):
        await session.execute(text(statement))
    await session.rollback()


@requires_postgres
async def test_postgres_denial_row_round_trip(
    pg_engine_and_schema: tuple[AsyncSession, str],
) -> None:
    session, _ = pg_engine_and_schema
    session.add(DenialLogSchema(caller_id="emp-basic", requested_tier="team", reason="above_tier"))
    await session.flush()
    count = await session.scalar(text("SELECT count(*) FROM denial_log"))
    assert count == 1
    assert AuditLogSchema.__tablename__ == "audit_log"
