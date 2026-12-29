"""Postgres engine and session factory with an explicit startup/shutdown lifecycle."""

from collections.abc import AsyncGenerator
from contextlib import AbstractAsyncContextManager, asynccontextmanager
from typing import Protocol

from injector import inject
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.ext.asyncio import (
    AsyncEngine,
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)

from src.configs.app_settings import AppSettings
from src.exceptions.base_exceptions import BaseAppException
from src.infra_services.base_infra_service import BaseInfraService


class PostgresSessionFactory(Protocol):
    def __call__(self) -> AbstractAsyncContextManager[AsyncSession]: ...


class PostgresConnectionError(BaseAppException):
    code = "POSTGRES_CONNECTION_FAILED"
    status_code = 503


class PostgresService(BaseInfraService):
    @inject
    def __init__(self) -> None:
        super().__init__()
        self._settings = AppSettings.get_instance()
        self._engine: AsyncEngine | None = None
        self._sessionmaker: async_sessionmaker[AsyncSession] | None = None

    async def initialize(self) -> None:
        engine = create_async_engine(self._settings.database_url, pool_pre_ping=True)
        try:
            async with engine.connect() as connection:
                await connection.execute(text("SELECT 1"))
        except (SQLAlchemyError, OSError) as exc:
            await engine.dispose()
            raise PostgresConnectionError("Could not connect to Postgres") from exc
        self._engine = engine
        self._sessionmaker = async_sessionmaker(engine, expire_on_commit=False)
        self.logger.info("Postgres pool opened")

    async def close(self) -> None:
        if self._engine is not None:
            await self._engine.dispose()
        self._engine = None
        self._sessionmaker = None
        self.logger.info("Postgres pool closed")

    async def health_check(self) -> bool:
        if self._engine is None:
            return False
        try:
            async with self._engine.connect() as connection:
                await connection.execute(text("SELECT 1"))
        except (SQLAlchemyError, OSError):
            return False
        return True

    def get_session_factory(self) -> PostgresSessionFactory:
        """Factory for one transactional session; a caller keeps it open across all its writes.

        Business and audit writes of one operation share the session so they commit or roll
        back together (ADR-004, REQ-37). Commit on clean exit, rollback on exception.
        """
        if self._sessionmaker is None:
            raise RuntimeError("PostgresService.initialize() must run before get_session_factory()")
        sessionmaker = self._sessionmaker

        @asynccontextmanager
        async def session_scope() -> AsyncGenerator[AsyncSession]:
            async with sessionmaker() as session, session.begin():
                yield session

        return session_scope
