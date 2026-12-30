"""Token helpers for live verify.

Two kinds of token are built here:

* tampered tokens: valid JWT shape, random signature, never accepted (denial probes);
* signed tokens: RS256, signed with the POC signing key named in `tests/config.yaml`
  (`auth.signing_key_path`). The API verifies them with the matching public key
  (`APP_JWT_PUBLIC_KEY_PATH`). This is the D-1 stand-in: the real organisation SSO is not
  used (deferred by POC decision; see the D-1 record in the as-built detail).
"""

import base64
import json
import secrets
import time
from pathlib import Path

import jwt

_SIGNED_TOKEN_TTL_SECONDS = 600


def _b64(data: bytes) -> str:
    return base64.urlsafe_b64encode(data).rstrip(b"=").decode()


def build_tampered_token(user_id: str) -> str:
    """A well-formed RS256 JWT shape carrying `user_id` with a random (invalid) signature."""
    header = _b64(json.dumps({"alg": "RS256", "typ": "JWT"}).encode())
    # Far-future expiry so a denial cannot be explained by expiry alone.
    body = _b64(json.dumps({"user_id": user_id, "exp": 4102444800}).encode())
    signature = _b64(secrets.token_bytes(256))
    return f"{header}.{body}.{signature}"


def build_signed_token(user_id: str, signing_key_path: Path) -> str:
    """A short-lived RS256 token for `user_id`, signed with the POC private key."""
    claims: dict[str, str | int] = {
        "user_id": user_id,
        "exp": int(time.time()) + _SIGNED_TOKEN_TTL_SECONDS,
    }
    return jwt.encode(claims, signing_key_path.expanduser().read_bytes(), algorithm="RS256")
