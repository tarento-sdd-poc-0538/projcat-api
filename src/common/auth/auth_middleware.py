"""Token verification at the edge: RS256 only, key from configuration, deny by default."""

from collections.abc import Awaitable, Callable
from dataclasses import dataclass
from pathlib import Path

import jwt
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric.rsa import RSAPublicKey
from fastapi import Request, Response
from fastapi.responses import JSONResponse
from pydantic import ValidationError
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.types import ASGIApp

from src.exceptions.base_exceptions import UnauthorizedError
from src.models.auth_models import AuthContext
from src.models.error_models import ErrorBody, ErrorEnvelope

_ALGORITHM = "RS256"
_BEARER_PREFIX = "Bearer "
_DENIED_MESSAGE = "Authentication required"


@dataclass(frozen=True)
class AuthConfig:
    public_key: RSAPublicKey
    public_paths: tuple[str, ...]

    @classmethod
    def from_key_path(cls, key_path: Path, public_paths: tuple[str, ...]) -> "AuthConfig":
        """Load the RS256 public PEM. Raises at startup if it is missing or not RSA."""
        key = serialization.load_pem_public_key(key_path.read_bytes())
        if not isinstance(key, RSAPublicKey):
            raise ValueError(f"JWT public key at {key_path} is not an RSA public key")
        return cls(public_key=key, public_paths=public_paths)


def _denied() -> JSONResponse:
    envelope = ErrorEnvelope(error=ErrorBody(code=UnauthorizedError.code, message=_DENIED_MESSAGE))
    return JSONResponse(
        status_code=UnauthorizedError.status_code, content=envelope.model_dump(mode="json")
    )


class AuthMiddleware(BaseHTTPMiddleware):
    def __init__(self, app: ASGIApp, config: AuthConfig) -> None:
        super().__init__(app)
        self._config = config

    def _is_public(self, path: str) -> bool:
        return any(path == p or path.startswith(p + "/") for p in self._config.public_paths)

    def _verify(self, token: str) -> AuthContext | None:
        try:
            claims = jwt.decode(
                token,
                self._config.public_key,
                algorithms=[_ALGORITHM],
                options={"require": ["exp"]},
            )
        except jwt.PyJWTError:
            return None
        try:
            return AuthContext.model_validate({"user_id": claims.get("user_id")})
        except ValidationError:
            return None

    async def dispatch(
        self, request: Request, call_next: Callable[[Request], Awaitable[Response]]
    ) -> Response:
        if self._is_public(request.url.path):
            return await call_next(request)
        header = request.headers.get("Authorization", "")
        if not header.startswith(_BEARER_PREFIX):
            return _denied()
        context = self._verify(header.removeprefix(_BEARER_PREFIX).strip())
        if context is None:
            return _denied()
        request.state.auth = context
        return await call_next(request)
