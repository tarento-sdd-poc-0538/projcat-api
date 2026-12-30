"""Directory contract: one suite, run against the recorded fake and the config-file stand-in.

The real directory is NOT exercised (D-1 deferred by POC decision). When a real client exists,
add it to `_SOURCES`; the same assertions are the swap check.
"""

import json
from collections.abc import Sequence
from pathlib import Path

import pytest

from src.infra_services.directory_client_service import ConfigFileDirectorySource, DirectorySource
from src.models.directory_models import DirectoryUser

_USERS = [
    DirectoryUser(user_id="c-1", display_name="Current", employed=True),
    DirectoryUser(user_id="c-admin", display_name="Admin", employed=True, is_admin=True),
    DirectoryUser(user_id="c-exited", display_name="Exited", employed=False),
]


class _RecordedFakeSource:
    async def fetch(self, user_ids: Sequence[str]) -> dict[str, DirectoryUser]:
        wanted = set(user_ids)
        return {u.user_id: u for u in _USERS if u.user_id in wanted}


@pytest.fixture(params=["recorded-fake", "config-file-stand-in"])
def source(request: pytest.FixtureRequest, tmp_path: Path) -> DirectorySource:
    if request.param == "recorded-fake":
        return _RecordedFakeSource()
    path = tmp_path / "users.json"
    path.write_text(json.dumps({"users": [u.model_dump() for u in _USERS]}))
    return ConfigFileDirectorySource(path)


async def test_known_user_maps_employment_and_admin_flags(source: DirectorySource) -> None:
    found = await source.fetch(["c-1", "c-admin"])
    assert found["c-1"].employed is True and found["c-1"].is_admin is False
    assert found["c-admin"].is_admin is True


async def test_exited_identity_is_reported_not_employed(source: DirectorySource) -> None:
    found = await source.fetch(["c-exited"])
    assert found["c-exited"].employed is False


async def test_unknown_users_are_absent(source: DirectorySource) -> None:
    assert await source.fetch(["nobody"]) == {}


async def test_batch_call_returns_every_known_id_once(source: DirectorySource) -> None:
    found = await source.fetch(["c-1", "c-exited", "nobody"])
    assert sorted(found) == ["c-1", "c-exited"]


async def test_empty_batch_is_empty(source: DirectorySource) -> None:
    assert await source.fetch([]) == {}
