"""Directory client (ADR-003): live lookup per request, request-scoped memo only, fail closed.

D-1 is deferred by POC decision: the source is a config-backed stand-in. The real SSO/directory
has not been contacted. Replacing the source changes nothing above `DirectorySource`.
"""

import asyncio
import time
from collections.abc import Sequence
from pathlib import Path
from typing import Protocol

from injector import inject
from pydantic import ValidationError

from src.configs.app_settings import AppSettings
from src.exceptions.directory_exceptions import DirectoryUnavailableError
from src.infra_services.base_infra_service import BaseInfraService
from src.models.directory_models import DirectoryUser, DirectoryUsersFile


class DirectorySource(Protocol):
    """One batch read of the directory. Returns only users that exist; raises on failure."""

    async def fetch(self, user_ids: Sequence[str]) -> dict[str, DirectoryUser]: ...


class ConfigFileDirectorySource:
    """Stand-in source: the users file is re-read on every call, so edits apply next request."""

    def __init__(self, path: Path) -> None:
        self._path = path

    async def fetch(self, user_ids: Sequence[str]) -> dict[str, DirectoryUser]:
        raw = await asyncio.to_thread(self._path.read_text)
        parsed = DirectoryUsersFile.model_validate_json(raw)
        wanted = set(user_ids)
        return {user.user_id: user for user in parsed.users if user.user_id in wanted}


class DirectoryRequestScope:
    """Memo for one request. A new request opens a new scope; nothing is cached across them."""

    def __init__(self, service: "DirectoryClientService") -> None:
        self._service = service
        self._memo: dict[str, DirectoryUser | None] = {}

    async def resolve_caller(self, user_id: str) -> DirectoryUser | None:
        """The caller's directory state, or None when the directory does not know them."""
        found = await self.resolve_many([user_id])
        return found.get(user_id)

    async def resolve_many(self, user_ids: Sequence[str]) -> dict[str, DirectoryUser]:
        """Known users among `user_ids`; one directory call covers every id not yet memoised."""
        missing = [uid for uid in dict.fromkeys(user_ids) if uid not in self._memo]
        if missing:
            fetched = await self._service.fetch(missing)
            for uid in missing:
                self._memo[uid] = fetched.get(uid)
        resolved: dict[str, DirectoryUser] = {}
        for uid in user_ids:
            user = self._memo[uid]
            if user is not None:
                resolved[uid] = user
        return resolved


class DirectoryClientService(BaseInfraService):
    @inject
    def __init__(self) -> None:
        super().__init__()
        self._settings = AppSettings.get_instance()
        self._source: DirectorySource | None = None

    def _build_source(self) -> DirectorySource:
        return ConfigFileDirectorySource(self._settings.directory_users_path)

    async def initialize(self) -> None:
        self._source = self._build_source()
        await self.fetch([])  # fail fast at startup if the source is unreadable
        self.logger.info("Directory source ready")

    async def close(self) -> None:
        self._source = None

    async def health_check(self) -> bool:
        try:
            await self.fetch([])
        except (DirectoryUnavailableError, RuntimeError):
            return False
        return True

    def open_request_scope(self) -> DirectoryRequestScope:
        return DirectoryRequestScope(self)

    async def fetch(self, user_ids: Sequence[str]) -> dict[str, DirectoryUser]:
        """One uncached directory call. Any failure becomes a typed error; payload is not logged."""
        if self._source is None:
            raise RuntimeError("DirectoryClientService.initialize() must run before lookups")
        started = time.monotonic()
        try:
            return await self._source.fetch(user_ids)
        except (OSError, ValueError, ValidationError, DirectoryUnavailableError) as exc:
            self.logger.error(
                "Directory lookup failed",
                operation="fetch",
                error_type=type(exc).__name__,
                latency_ms=round((time.monotonic() - started) * 1000),
            )
            raise DirectoryUnavailableError("Directory is unavailable") from exc
