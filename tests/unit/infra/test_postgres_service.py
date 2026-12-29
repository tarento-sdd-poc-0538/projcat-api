"""PostgresService lifecycle with a fake engine: no external I/O."""

import os
from collections.abc import Callable
from pathlib import Path
from types import TracebackType
from typing import Self

import pytest
from sqlalchemy.exc import OperationalError

from src.infra_services import postgres_service as module
from src.infra_services.postgres_service import PostgresConnectionError, PostgresService


class _FakeConnection:
    def __init__(self, fail: bool) -> None:
        self._fail = fail

    async def __aenter__(self) -> Self:
        if self._fail:
            raise OperationalError("SELECT 1", {}, OSError("refused"))
        return self

    async def __aexit__(
        self,
        exc_type: type[BaseException] | None,
        exc: BaseException | None,
        tb: TracebackType | None,
    ) -> None:
        return None

    async def execute(self, statement: object) -> None:
        return None


class _FakeEngine:
    def __init__(self, fail: bool) -> None:
        self.fail = fail
        self.disposed = False

    def connect(self) -> _FakeConnection:
        return _FakeConnection(self.fail)

    async def dispose(self) -> None:
        self.disposed = True


class _FakeSession:
    def __init__(self, log: list[str]) -> None:
        self._log = log

    async def __aenter__(self) -> Self:
        self._log.append("open")
        return self

    async def __aexit__(
        self,
        exc_type: type[BaseException] | None,
        exc: BaseException | None,
        tb: TracebackType | None,
    ) -> None:
        self._log.append("close")

    def begin(self) -> "_FakeTransaction":
        return _FakeTransaction(self._log)


class _FakeTransaction:
    def __init__(self, log: list[str]) -> None:
        self._log = log

    async def __aenter__(self) -> Self:
        return self

    async def __aexit__(
        self,
        exc_type: type[BaseException] | None,
        exc: BaseException | None,
        tb: TracebackType | None,
    ) -> None:
        self._log.append("rollback" if exc_type else "commit")


def _install_fakes(monkeypatch: pytest.MonkeyPatch, engine: _FakeEngine, log: list[str]) -> None:
    def fake_create_engine(url: str, pool_pre_ping: bool = False) -> _FakeEngine:
        return engine

    def fake_sessionmaker(
        bind: object, expire_on_commit: bool = True
    ) -> Callable[[], _FakeSession]:
        return lambda: _FakeSession(log)

    monkeypatch.setattr(module, "create_async_engine", fake_create_engine)
    monkeypatch.setattr(module, "async_sessionmaker", fake_sessionmaker)


async def test_initialize_then_close_disposes_engine(
    app_env: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    engine = _FakeEngine(fail=False)
    _install_fakes(monkeypatch, engine, [])
    service = PostgresService()
    await service.initialize()
    assert await service.health_check() is True
    await service.close()
    assert engine.disposed is True
    assert await service.health_check() is False


async def test_failed_connection_raises_typed_error_and_disposes(
    app_env: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    engine = _FakeEngine(fail=True)
    _install_fakes(monkeypatch, engine, [])
    service = PostgresService()
    with pytest.raises(PostgresConnectionError) as info:
        await service.initialize()
    assert info.value.code == "POSTGRES_CONNECTION_FAILED"
    assert engine.disposed is True


async def test_session_spans_one_transaction_and_commits(
    app_env: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    log: list[str] = []
    _install_fakes(monkeypatch, _FakeEngine(fail=False), log)
    service = PostgresService()
    await service.initialize()
    async with service.get_session_factory()():
        log.append("business-write")
        log.append("audit-write")
    assert log == ["open", "business-write", "audit-write", "commit", "close"]


async def test_session_rolls_back_on_error(app_env: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    log: list[str] = []
    _install_fakes(monkeypatch, _FakeEngine(fail=False), log)
    service = PostgresService()
    await service.initialize()
    with pytest.raises(ValueError):
        async with service.get_session_factory()():
            raise ValueError("boom")
    assert log == ["open", "rollback", "close"]


def test_session_factory_before_initialize_fails_fast(app_env: Path) -> None:
    with pytest.raises(RuntimeError, match="initialize"):
        PostgresService().get_session_factory()


def test_create_migration_script_is_executable_and_autogenerates() -> None:
    script = Path("scripts/create_postgres_migration.sh")
    assert os.access(script, os.X_OK)
    assert "revision --autogenerate" in script.read_text()
