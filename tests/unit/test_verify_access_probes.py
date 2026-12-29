"""The verify_access probe logic itself, run in-process (the live run is human-owned)."""

from pathlib import Path

from fastapi import FastAPI
from fastapi.testclient import TestClient

from tests._helpers.tokens import build_tampered_token
from tests.conftest import build_app
from tests.verify.verify_access import IdentityPack, run_all

_PACK = IdentityPack.model_validate_json(
    Path("tests/fixtures/cap-02-access/identities.example.json").read_text()
)


def test_probes_pass_against_the_real_edge(app_env: Path) -> None:
    with TestClient(build_app()) as client:
        assert run_all(client, _PACK) == 0


def test_probes_fail_when_a_denied_call_returns_data(app_env: Path, capsys: object) -> None:
    leaky = FastAPI()

    @leaky.get("/api/v1/projects")
    async def projects() -> dict[str, list[str]]:
        return {"projects": ["x"]}

    with TestClient(leaky) as client:
        assert run_all(client, _PACK) == 1


def test_tampered_token_has_jwt_shape() -> None:
    token = build_tampered_token("u-1")
    assert token.count(".") == 2
