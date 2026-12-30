"""DirectoryClientService: fail closed, request-scoped memo, no payload in logs."""

from collections.abc import Iterator, Sequence
from pathlib import Path

import pytest

from src.exceptions.directory_exceptions import DirectoryUnavailableError
from src.infra_services.directory_client_service import (
    ConfigFileDirectorySource,
    DirectoryClientService,
    DirectorySource,
)
from src.logging.setup_logging import get_logger
from src.models.directory_models import DirectoryUser

_SECRET_NAME = "Secret Person Name"


class _CountingSource:
    def __init__(self, fail: Exception | None = None) -> None:
        self.calls: list[list[str]] = []
        self.fail = fail
        self._users = {
            "u-1": DirectoryUser(user_id="u-1", display_name=_SECRET_NAME, employed=True),
            "u-2": DirectoryUser(user_id="u-2", display_name="Other", employed=False),
        }

    async def fetch(self, user_ids: Sequence[str]) -> dict[str, DirectoryUser]:
        self.calls.append(list(user_ids))
        if self.fail is not None:
            raise self.fail
        return {uid: self._users[uid] for uid in user_ids if uid in self._users}


def _service(app_env: Path, source: DirectorySource) -> DirectoryClientService:
    class _Service(DirectoryClientService):
        def _build_source(self) -> DirectorySource:
            return source

    return _Service()


@pytest.fixture
def log_lines() -> Iterator[list[str]]:
    lines: list[str] = []

    def sink(message: object) -> None:
        lines.append(str(message))

    sink_id = get_logger().add(sink, level="DEBUG")
    yield lines
    get_logger().remove(sink_id)


async def test_second_lookup_in_one_request_does_not_call_directory_again(app_env: Path) -> None:
    source = _CountingSource()
    service = _service(app_env, source)
    await service.initialize()
    source.calls.clear()
    scope = service.open_request_scope()
    first = await scope.resolve_caller("u-1")
    second = await scope.resolve_caller("u-1")
    assert first == second
    assert source.calls == [["u-1"]]


async def test_a_new_request_calls_the_directory_again(app_env: Path) -> None:
    source = _CountingSource()
    service = _service(app_env, source)
    await service.initialize()
    source.calls.clear()
    await service.open_request_scope().resolve_caller("u-1")
    await service.open_request_scope().resolve_caller("u-1")
    assert source.calls == [["u-1"], ["u-1"]]


async def test_unknown_user_is_none_and_memoised(app_env: Path) -> None:
    source = _CountingSource()
    service = _service(app_env, source)
    await service.initialize()
    source.calls.clear()
    scope = service.open_request_scope()
    assert await scope.resolve_caller("ghost") is None
    assert await scope.resolve_caller("ghost") is None
    assert source.calls == [["ghost"]]


async def test_resolve_many_fetches_only_unmemoised_ids(app_env: Path) -> None:
    source = _CountingSource()
    service = _service(app_env, source)
    await service.initialize()
    source.calls.clear()
    scope = service.open_request_scope()
    await scope.resolve_caller("u-1")
    many = await scope.resolve_many(["u-1", "u-2", "ghost"])
    assert sorted(many) == ["u-1", "u-2"]
    assert source.calls == [["u-1"], ["u-2", "ghost"]]


async def test_unreachable_directory_raises_typed_error_and_logs_error_without_payload(
    app_env: Path, log_lines: list[str]
) -> None:
    source = _CountingSource()
    service = _service(app_env, source)
    await service.initialize()
    source.fail = OSError(f"connection refused {_SECRET_NAME}")
    with pytest.raises(DirectoryUnavailableError) as info:
        await service.open_request_scope().resolve_caller("u-1")
    assert info.value.code == "DIRECTORY_UNAVAILABLE"
    errors = [line for line in log_lines if "ERROR" in line]
    assert errors, "an ERROR log line is required"
    assert not any(_SECRET_NAME in line for line in log_lines)


async def test_malformed_response_raises_typed_error(app_env: Path, tmp_path: Path) -> None:
    bad = tmp_path / "bad.json"
    bad.write_text('{"users": [{"user_id": "", "employed": "maybe"}]}')

    class _Service(DirectoryClientService):
        def _build_source(self) -> DirectorySource:
            return ConfigFileDirectorySource(bad)

    with pytest.raises(DirectoryUnavailableError):
        await _Service().initialize()


async def test_missing_file_fails_fast_at_startup(app_env: Path, tmp_path: Path) -> None:
    class _Service(DirectoryClientService):
        def _build_source(self) -> DirectorySource:
            return ConfigFileDirectorySource(tmp_path / "absent.json")

    with pytest.raises(DirectoryUnavailableError):
        await _Service().initialize()


async def test_stand_in_reads_the_file_on_every_call(app_env: Path, tmp_path: Path) -> None:
    users = tmp_path / "users.json"
    users.write_text('{"users": [{"user_id": "u-1", "display_name": "A", "employed": true}]}')

    class _Service(DirectoryClientService):
        def _build_source(self) -> DirectorySource:
            return ConfigFileDirectorySource(users)

    service = _Service()
    await service.initialize()
    before = await service.open_request_scope().resolve_caller("u-1")
    users.write_text('{"users": [{"user_id": "u-1", "display_name": "A", "employed": false}]}')
    after = await service.open_request_scope().resolve_caller("u-1")
    assert before is not None and before.employed is True
    assert after is not None and after.employed is False


async def test_lookup_before_initialize_fails_fast(app_env: Path) -> None:
    with pytest.raises(RuntimeError, match="initialize"):
        await DirectoryClientService().fetch(["u-1"])
