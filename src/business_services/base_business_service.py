"""Startup-flag base for business services (no resource ownership)."""

from typing import Any

from src.logging.setup_logging import get_logger


class BaseBusinessService:
    def __init__(self) -> None:
        self.logger: Any = get_logger()
        self._initialized = False

    async def initialize(self) -> None:
        self._initialized = True

    async def close(self) -> None:
        self._initialized = False

    async def health_check(self) -> bool:
        return self._initialized
