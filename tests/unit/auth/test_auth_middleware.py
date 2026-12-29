"""Edge token verification: deny by default, RS256 only, user_id only."""

import base64
import hashlib
import hmac
import json
import time
from pathlib import Path

import jwt
import pytest
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import ec
from fastapi import FastAPI, Request
from fastapi.testclient import TestClient

from src.common.auth.auth_middleware import AuthConfig
from src.models.auth_models import AuthContext
from src.models.error_models import ErrorEnvelope
from tests.conftest import TestKeyPair, build_app


def _token(private_pem: bytes, **overrides: object) -> str:
    claims: dict[str, object] = {"user_id": "u-1", "exp": int(time.time()) + 300}
    claims.update(overrides)
    return jwt.encode({k: v for k, v in claims.items() if v is not None}, private_pem, "RS256")


def _b64(data: bytes) -> str:
    return base64.urlsafe_b64encode(data).rstrip(b"=").decode()


def _hs256_token(secret: bytes) -> str:
    """Hand-built HS256 token (PyJWT refuses to sign with a PEM secret)."""
    header = _b64(json.dumps({"alg": "HS256", "typ": "JWT"}).encode())
    body = _b64(json.dumps({"user_id": "u-1", "exp": int(time.time()) + 300}).encode())
    signature = hmac.new(secret, f"{header}.{body}".encode(), hashlib.sha256).digest()
    return f"{header}.{body}.{_b64(signature)}"


def _app_with_protected_route() -> FastAPI:
    app = build_app()

    async def whoami(request: Request) -> dict[str, str | None]:
        ctx = AuthContext.model_validate(request.state.auth)
        return {"user_id": ctx.user_id, "tenant_id": ctx.tenant_id, "role": ctx.role}

    app.add_api_route("/whoami", whoami)
    return app


def _assert_denied(response_json: object, status: int, expected: int = 401) -> None:
    assert status == expected
    envelope = ErrorEnvelope.model_validate(response_json)
    assert envelope.error.code == "UNAUTHORIZED"
    assert set(envelope.model_dump()) == {"error"}


def test_no_token_is_denied_with_envelope(app_env: Path) -> None:
    with TestClient(_app_with_protected_route()) as client:
        response = client.get("/whoami")
    _assert_denied(response.json(), response.status_code)


def test_unknown_route_without_token_is_denied_not_404(app_env: Path) -> None:
    with TestClient(_app_with_protected_route()) as client:
        response = client.get("/projects")
    _assert_denied(response.json(), response.status_code)


def test_public_health_needs_no_token(app_env: Path) -> None:
    with TestClient(_app_with_protected_route()) as client:
        assert client.get("/health").status_code == 200


def test_bad_signature_is_denied(app_env: Path, other_key_pair: TestKeyPair) -> None:
    token = _token(other_key_pair.private_pem)
    with TestClient(_app_with_protected_route()) as client:
        response = client.get("/whoami", headers={"Authorization": f"Bearer {token}"})
    _assert_denied(response.json(), response.status_code)


def test_expired_token_is_denied(app_env: Path, key_pair: TestKeyPair) -> None:
    token = _token(key_pair.private_pem, exp=int(time.time()) - 10)
    with TestClient(_app_with_protected_route()) as client:
        response = client.get("/whoami", headers={"Authorization": f"Bearer {token}"})
    _assert_denied(response.json(), response.status_code)


def test_token_without_expiry_is_denied(app_env: Path, key_pair: TestKeyPair) -> None:
    token = jwt.encode({"user_id": "u-1"}, key_pair.private_pem, "RS256")
    with TestClient(_app_with_protected_route()) as client:
        response = client.get("/whoami", headers={"Authorization": f"Bearer {token}"})
    _assert_denied(response.json(), response.status_code)


def test_token_without_user_id_is_denied(app_env: Path, key_pair: TestKeyPair) -> None:
    token = jwt.encode({"exp": int(time.time()) + 300}, key_pair.private_pem, "RS256")
    with TestClient(_app_with_protected_route()) as client:
        response = client.get("/whoami", headers={"Authorization": f"Bearer {token}"})
    _assert_denied(response.json(), response.status_code)


def test_hs256_token_signed_with_public_key_is_denied(app_env: Path, key_pair: TestKeyPair) -> None:
    """Algorithm-confusion attempt: HS256 keyed with the public PEM must not verify."""
    token = _hs256_token(key_pair.public_pem)
    with TestClient(_app_with_protected_route()) as client:
        response = client.get("/whoami", headers={"Authorization": f"Bearer {token}"})
    _assert_denied(response.json(), response.status_code)


def test_unsigned_token_is_denied(app_env: Path) -> None:
    header = _b64(json.dumps({"alg": "none", "typ": "JWT"}).encode())
    body = _b64(json.dumps({"user_id": "u-1", "exp": int(time.time()) + 300}).encode())
    token = f"{header}.{body}."
    with TestClient(_app_with_protected_route()) as client:
        response = client.get("/whoami", headers={"Authorization": f"Bearer {token}"})
    _assert_denied(response.json(), response.status_code)


def test_malformed_header_is_denied(app_env: Path) -> None:
    with TestClient(_app_with_protected_route()) as client:
        response = client.get("/whoami", headers={"Authorization": "Bearer not-a-jwt"})
        basic = client.get("/whoami", headers={"Authorization": "Basic abc"})
    _assert_denied(response.json(), response.status_code)
    _assert_denied(basic.json(), basic.status_code)


def test_valid_token_exposes_user_id_only(app_env: Path, key_pair: TestKeyPair) -> None:
    token = _token(key_pair.private_pem, tenant_id="t-9", role="admin")
    with TestClient(_app_with_protected_route()) as client:
        response = client.get("/whoami", headers={"Authorization": f"Bearer {token}"})
    assert response.status_code == 200
    assert response.json() == {"user_id": "u-1", "tenant_id": None, "role": None}


def test_edge_code_never_references_tenant_or_role() -> None:
    source = Path("src/common/auth/auth_middleware.py").read_text()
    assert "tenant_id" not in source
    assert "role" not in source


def test_missing_key_file_fails_at_startup(app_env: Path) -> None:
    app_env.unlink()
    with pytest.raises(FileNotFoundError):
        build_app()


def test_non_rsa_key_fails_at_startup(app_env: Path, tmp_path: Path) -> None:
    pem = (
        ec.generate_private_key(ec.SECP256R1())
        .public_key()
        .public_bytes(serialization.Encoding.PEM, serialization.PublicFormat.SubjectPublicKeyInfo)
    )
    path = tmp_path / "ec.pem"
    path.write_bytes(pem)
    with pytest.raises(ValueError, match="not an RSA public key"):
        AuthConfig.from_key_path(path, public_paths=("/health",))
