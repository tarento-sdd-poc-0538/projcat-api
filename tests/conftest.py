"""Shared pytest fixtures: test verification key pair and required settings env."""

import json
from collections.abc import Iterator
from dataclasses import dataclass
from pathlib import Path

import pytest
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import rsa
from fastapi import FastAPI
from injector import Binder, Module

from src.app import create_app
from src.configs.app_settings import AppSettings
from src.di.dependency_container import reset_container
from src.infra_services.postgres_service import PostgresService


class FakePostgresService(PostgresService):
    """Lifecycle-only stand-in so app tests never need a live database."""

    async def initialize(self) -> None:
        return None

    async def close(self) -> None:
        return None


class FakeDatabaseModule(Module):
    def configure(self, binder: Binder) -> None:
        binder.bind(PostgresService, to=FakePostgresService)


DIRECTORY_USERS_JSON = json.dumps(
    {
        "users": [
            {"user_id": "emp-basic", "display_name": "Basic", "employed": True},
            {"user_id": "emp-member", "display_name": "Member", "employed": True},
            {"user_id": "emp-admin", "display_name": "Admin", "employed": True, "is_admin": True},
            {"user_id": "emp-exited", "display_name": "Exited", "employed": False},
            {"user_id": "emp-owner", "display_name": "Owner", "employed": True},
            {
                "user_id": "emp-leader",
                "display_name": "Lead",
                "employed": True,
                "is_leadership": True,
            },
        ]
    }
)


def build_app() -> FastAPI:
    """`create_app()` with the database replaced by a fake (container override)."""
    return create_app(extra_modules=[FakeDatabaseModule()])


@dataclass(frozen=True)
class TestKeyPair:
    __test__ = False
    private_pem: bytes
    public_pem: bytes


def _generate_key_pair() -> TestKeyPair:
    key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    private_pem = key.private_bytes(
        serialization.Encoding.PEM,
        serialization.PrivateFormat.PKCS8,
        serialization.NoEncryption(),
    )
    public_pem = key.public_key().public_bytes(
        serialization.Encoding.PEM, serialization.PublicFormat.SubjectPublicKeyInfo
    )
    return TestKeyPair(private_pem=private_pem, public_pem=public_pem)


@pytest.fixture(scope="session")
def key_pair() -> TestKeyPair:
    return _generate_key_pair()


@pytest.fixture(scope="session")
def other_key_pair() -> TestKeyPair:
    return _generate_key_pair()


@pytest.fixture
def app_env(
    key_pair: TestKeyPair, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> Iterator[Path]:
    """Set required settings env with a test verification key; reset cached singletons."""
    key_path = tmp_path / "jwt_public.pem"
    key_path.write_bytes(key_pair.public_pem)
    monkeypatch.setenv("APP_ENVIRONMENT", "test")
    monkeypatch.setenv("APP_DATABASE_URL", "postgresql+asyncpg://test:test@localhost/test")
    monkeypatch.setenv("APP_JWT_PUBLIC_KEY_PATH", str(key_path))
    users_path = tmp_path / "directory_users.json"
    users_path.write_text(DIRECTORY_USERS_JSON)
    monkeypatch.setenv("APP_DIRECTORY_USERS_PATH", str(users_path))
    AppSettings.reset_instance()
    reset_container()
    yield key_path
    AppSettings.reset_instance()
    reset_container()
