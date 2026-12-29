"""App startup, health route and error envelope."""

import time

import jwt
import pytest
from fastapi.testclient import TestClient
from pydantic import ValidationError

from src.configs.app_settings import AppSettings
from src.exceptions.base_exceptions import BaseAppException
from src.models.error_models import ErrorEnvelope
from tests.conftest import TestKeyPair, build_app


class _TeapotError(BaseAppException):
    code = "TEAPOT"
    status_code = 418


def test_health_returns_ok(app_env: object) -> None:
    with TestClient(build_app()) as client:
        response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_app_exception_renders_standard_envelope(app_env: object, key_pair: TestKeyPair) -> None:
    app = build_app()

    async def boom() -> None:
        raise _TeapotError("short and stout")

    app.add_api_route("/boom", boom)
    with TestClient(app) as client:
        token = jwt.encode(
            {"user_id": "u-1", "exp": int(time.time()) + 300}, key_pair.private_pem, "RS256"
        )
        response = client.get("/boom", headers={"Authorization": f"Bearer {token}"})
    assert response.status_code == 418
    envelope = ErrorEnvelope.model_validate(response.json())
    assert envelope.error.code == "TEAPOT"
    assert envelope.error.message == "short and stout"


def test_responses_carry_correlation_id(app_env: object) -> None:
    with TestClient(build_app()) as client:
        response = client.get("/health", headers={"X-Correlation-ID": "abc-123"})
    assert response.headers["X-Correlation-ID"] == "abc-123"


def test_missing_required_settings_fail_fast(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    for name in ("APP_ENVIRONMENT", "APP_DATABASE_URL", "APP_JWT_PUBLIC_KEY_PATH"):
        monkeypatch.delenv(name, raising=False)
    AppSettings.reset_instance()
    with pytest.raises(ValidationError):
        AppSettings.get_instance()
