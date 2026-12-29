"""Token helpers for live verify.

W0 only needs denial probes, so only synthetic, never-valid tokens are built here. Acquiring a
real token from the organisation SSO is added in W1, once premise D-1 of the technical review
(static RS256 public key) is verified.
"""

import base64
import json
import secrets


def _b64(data: bytes) -> str:
    return base64.urlsafe_b64encode(data).rstrip(b"=").decode()


def build_tampered_token(user_id: str) -> str:
    """A well-formed RS256 JWT shape carrying `user_id` with a random (invalid) signature."""
    header = _b64(json.dumps({"alg": "RS256", "typ": "JWT"}).encode())
    # Far-future expiry so a denial cannot be explained by expiry alone.
    body = _b64(json.dumps({"user_id": user_id, "exp": 4102444800}).encode())
    signature = _b64(secrets.token_bytes(256))
    return f"{header}.{body}.{signature}"
