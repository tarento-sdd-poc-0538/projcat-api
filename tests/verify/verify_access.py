"""Live verify CAP-02 / REQ-08: unauthenticated and tampered calls are denied with no data.

Run against a running API:  .venv/bin/python -m tests.verify.verify_access
Exit 0 only if every probe passes. Any 2xx on an unauthenticated call fails the run.
"""

import sys
from enum import StrEnum
from pathlib import Path
from typing import Protocol

from pydantic import BaseModel

from tests._helpers import api_paths
from tests._helpers.config import load_config
from tests._helpers.http_client import build_client
from tests._helpers.tokens import build_tampered_token


class ProbeKindType(StrEnum):
    ANONYMOUS = "anonymous"
    TAMPERED = "tampered"


class Probe(BaseModel):
    name: str
    kind: ProbeKindType
    user_id: str | None = None
    expected_status: int


class IdentityPack(BaseModel):
    probes: list[Probe]
    forbidden_body_fields: list[str]


type JsonValue = dict[str, JsonValue] | list[JsonValue] | str | int | float | bool | None


class ProbeResponse(Protocol):
    @property
    def status_code(self) -> int: ...

    @property
    def content(self) -> bytes: ...

    def json(self) -> JsonValue: ...


class GetClient(Protocol):
    """The slice of httpx.Client used here (also satisfied by FastAPI's TestClient)."""

    def get(self, url: str, *, headers: dict[str, str]) -> ProbeResponse: ...


def _keys(node: JsonValue) -> set[str]:
    found: set[str] = set()
    if isinstance(node, dict):
        for key, value in node.items():
            found.add(key)
            found |= _keys(value)
    elif isinstance(node, list):
        for item in node:
            found |= _keys(item)
    return found


def run_probe(client: GetClient, probe: Probe, forbidden: list[str]) -> list[str]:
    """Return failure messages for one probe (empty list means PASS)."""
    headers: dict[str, str] = {}
    if probe.kind is ProbeKindType.TAMPERED:
        if probe.user_id is None:
            return [f"{probe.name}: tampered probe needs user_id"]
        headers["Authorization"] = f"Bearer {build_tampered_token(probe.user_id)}"
    response = client.get(api_paths.projects(), headers=headers)
    failures: list[str] = []
    if response.status_code != probe.expected_status:
        failures.append(
            f"{probe.name}: expected {probe.expected_status}, got {response.status_code}"
        )
    body: JsonValue = response.json() if response.content else None
    leaked = _keys(body) & set(forbidden)
    if leaked:
        failures.append(f"{probe.name}: denied body contains project fields {sorted(leaked)}")
    return failures


def run_all(client: GetClient, pack: IdentityPack) -> int:
    exit_code = 0
    for probe in pack.probes:
        failures = run_probe(client, probe, pack.forbidden_body_fields)
        if failures:
            exit_code = 1
            for message in failures:
                print(f"FAIL: {message}")
        else:
            print(f"PASS: {probe.name} -> {probe.expected_status}, no project fields in body")
    return exit_code


def main() -> int:
    config = load_config()
    pack = IdentityPack.model_validate_json(Path(config.fixtures.identities_path).read_text())
    with build_client(config) as client:
        return run_all(client, pack)


if __name__ == "__main__":
    sys.exit(main())
