# prayog:covers: CAP-02, REQ-06, REQ-07, REQ-08, REQ-37
"""Live verify CAP-02: tier enforcement on the read surfaces, with no data for denied callers.

Run against a running API (human-run at wave-acceptance, never in CI):
    .venv/bin/python -m tests.verify.verify_access

Needs tests/config.yaml with `auth` (POC signing key), `seed` (database) and the seed pack, and the
API started with the matching public key and directory users file. Exit 0 only if every probe
passes. Probes: anonymous and tampered calls; a Basic-only identity on record and list (no Team or
Commercial content); a member (Team on the member project, Basic on another, and a membership
change applied on the next request); an exited identity denied on every surface; an admin reading
the audit entry for the seeded audited change. Unit tests own field-set equality; this script
looks for seeded sentinel values only.
"""

import sys
from enum import StrEnum
from pathlib import Path
from typing import Protocol

from pydantic import BaseModel

from tests._helpers import api_paths
from tests._helpers.config import load_config
from tests._helpers.http_client import build_client
from tests._helpers.seed import Seeder, SeedPack, load_pack
from tests._helpers.tokens import build_signed_token, build_tampered_token


class ProbeKindType(StrEnum):
    ANONYMOUS = "anonymous"
    TAMPERED = "tampered"


class Probe(BaseModel):
    name: str
    kind: ProbeKindType
    user_id: str | None = None
    expected_status: int


class IdentityNames(BaseModel):
    """Directory user ids per identity class (the exited one has `employed: false`)."""

    basic: str
    member: str
    admin: str
    exited: str


class IdentityPack(BaseModel):
    probes: list[Probe]
    forbidden_body_fields: list[str]
    identities: IdentityNames | None = None


type JsonValue = dict[str, JsonValue] | list[JsonValue] | str | int | float | bool | None


class ProbeResponse(Protocol):
    @property
    def status_code(self) -> int: ...

    @property
    def content(self) -> bytes: ...

    def json(self) -> JsonValue: ...


class GetClient(Protocol):
    """The slice of httpx.Client used here (also satisfied by FastAPI's TestClient)."""

    def get(
        self, url: str, *, headers: dict[str, str], params: dict[str, str] | None = None
    ) -> ProbeResponse: ...


class TokenSource(Protocol):
    def token_for(self, user_id: str) -> str: ...


class SeedControl(Protocol):
    def set_member_present(self, project_key: str, user_id: str, present: bool) -> None: ...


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


class PocTokenSource:
    """D-1 stand-in: tokens signed with the local POC private key."""

    def __init__(self, signing_key_path: Path) -> None:
        self._path = signing_key_path

    def token_for(self, user_id: str) -> str:
        return build_signed_token(user_id, self._path)


class _Run:
    """Collects PASS/FAIL lines for the tier scenarios."""

    def __init__(self) -> None:
        self.failed = False

    def check(self, name: str, ok: bool, detail: str = "") -> None:
        if ok:
            print(f"PASS: {name}")
        else:
            self.failed = True
            print(f"FAIL: {name}" + (f" ({detail})" if detail else ""))


def _text(response: ProbeResponse) -> str:
    return response.content.decode(errors="replace")


def _all_keys(response: ProbeResponse) -> set[str]:
    body: JsonValue = response.json() if response.content else None
    return _keys(body)


def run_tier_scenarios(
    client: GetClient,
    tokens: TokenSource,
    names: IdentityNames,
    pack: SeedPack,
    seed: SeedControl,
) -> int:
    """CAP-02 tier probes on record and list, member, exited and admin audit read."""
    run = _Run()
    team_fields, commercial_fields = set(pack.team_only_fields), set(pack.commercial_only_fields)
    member_project, other_project = pack.project("member-project"), pack.project("other-project")

    def get(user_id: str, path: str, params: dict[str, str] | None = None) -> ProbeResponse:
        headers = {"Authorization": f"Bearer {tokens.token_for(user_id)}"}
        return client.get(path, headers=headers, params=params)

    def record(project_id: object) -> str:
        return f"{api_paths.projects()}/{project_id}"

    def has_content(response: ProbeResponse, sentinel: str) -> bool:
        return sentinel in _text(response)

    # Basic-only identity: nothing above Basic on record and list (stop condition for the wave).
    for project in (member_project, other_project):
        response = get(names.basic, record(project.id))
        leaked = _all_keys(response) & (team_fields | commercial_fields)
        run.check(
            f"basic-only record {project.key}: 200, no Team/Commercial content",
            response.status_code == 200
            and not leaked
            and not has_content(response, pack.team_sentinel)
            and not has_content(response, pack.commercial_sentinel),
            f"status={response.status_code} leaked_fields={sorted(leaked)}",
        )
    masked = get(names.basic, record(member_project.id))
    run.check(
        "basic-only record of the confidential project: real client name absent",
        not has_content(masked, pack.real_client_name),
    )
    listing = get(names.basic, api_paths.projects(), {"limit": "200"})
    listed_leak = _all_keys(listing) & (team_fields | commercial_fields)
    run.check(
        "basic-only list: 200, no Team/Commercial content, real client name absent",
        listing.status_code == 200
        and not listed_leak
        and not has_content(listing, pack.team_sentinel)
        and not has_content(listing, pack.commercial_sentinel)
        and not has_content(listing, pack.real_client_name),
        f"status={listing.status_code} leaked_fields={sorted(listed_leak)}",
    )

    # Member: Team on the member project, Basic on the other, change applies on the next request.
    mine = get(names.member, record(member_project.id))
    run.check(
        "member record on the member project: Team content, no Commercial content",
        mine.status_code == 200
        and has_content(mine, pack.team_sentinel)
        and not has_content(mine, pack.commercial_sentinel),
        f"status={mine.status_code}",
    )
    other = get(names.member, record(other_project.id))
    run.check(
        "member record on another project: Basic only",
        other.status_code == 200 and not has_content(other, pack.team_sentinel),
        f"status={other.status_code}",
    )
    seed.set_member_present("member-project", names.member, False)
    try:
        after = get(names.member, record(member_project.id))
        run.check(
            "membership removed: next request is Basic",
            after.status_code == 200 and not has_content(after, pack.team_sentinel),
            f"status={after.status_code}",
        )
    finally:
        seed.set_member_present("member-project", names.member, True)
    restored = get(names.member, record(member_project.id))
    run.check(
        "membership restored: next request is Team again",
        has_content(restored, pack.team_sentinel),
    )

    # Exited identity: denied on every surface, no project data.
    surfaces = {
        "record": record(member_project.id),
        "list": api_paths.projects(),
        "audit": api_paths.audit_entries(),
    }
    for surface, path in surfaces.items():
        denied = get(names.exited, path)
        run.check(
            f"exited identity on {surface}: 401, no project data",
            denied.status_code == 401
            and not has_content(denied, "SMOKE-")
            and not (_all_keys(denied) & {"items", "name", "client"}),
            f"status={denied.status_code}",
        )

    # Admin reads the audit entry for the seeded audited change; a non-admin does not.
    change = pack.audited_change
    entries = get(names.admin, api_paths.audit_entries(), {"project_id": str(member_project.id)})
    body: JsonValue = entries.json() if entries.content else None
    items = body.get("items") if isinstance(body, dict) else None
    found = isinstance(items, list) and any(
        isinstance(item, dict)
        and item.get("subject") == change.subject
        and item.get("actor_id") == change.actor_id
        and item.get("event_type") == change.event_type.value
        and item.get("occurred_at")
        and item.get("project_id") == str(member_project.id)
        for item in items
    )
    run.check(
        "admin audit read: entry has actor, time, event type, project",
        entries.status_code == 200 and found,
        f"status={entries.status_code}",
    )
    refused = get(names.basic, api_paths.audit_entries())
    run.check(
        "non-admin audit read: 403, no entries",
        refused.status_code == 403 and not has_content(refused, change.subject),
        f"status={refused.status_code}",
    )
    return 1 if run.failed else 0


def main() -> int:
    config = load_config()
    pack = IdentityPack.model_validate_json(Path(config.fixtures.identities_path).read_text())
    with build_client(config) as client:
        exit_code = run_all(client, pack)
        if pack.identities is None:
            print("FAIL: identities missing from the identity pack")
            return 1
        if config.auth is None or config.seed is None or config.fixtures.seed_pack_path is None:
            print("FAIL: tests/config.yaml needs `auth`, `seed` and `fixtures.seed_pack_path`")
            return 1
        seed_pack = load_pack(config.fixtures.seed_pack_path)
        tokens = PocTokenSource(config.auth.signing_key_path)
        with Seeder(config.seed.database_url, seed_pack) as seeder:
            tier_code = run_tier_scenarios(client, tokens, pack.identities, seed_pack, seeder)
    return exit_code or tier_code


if __name__ == "__main__":
    sys.exit(main())
