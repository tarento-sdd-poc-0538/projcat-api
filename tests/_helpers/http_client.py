"""HTTP client for live verify scripts."""

import httpx

from tests._helpers.config import VerifyConfig


def build_client(config: VerifyConfig, bearer_token: str | None = None) -> httpx.Client:
    headers = {"Authorization": f"Bearer {bearer_token}"} if bearer_token else {}
    return httpx.Client(
        base_url=config.api.base_url, timeout=config.api.timeout_seconds, headers=headers
    )
