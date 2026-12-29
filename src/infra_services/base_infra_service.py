"""Lifecycle contract for services owning long-lived external resources."""

from abc import ABC, abstractmethod
from typing import Any

from src.logging.setup_logging import get_logger


class BaseInfraService(ABC):
    def __init__(self) -> None:
        self.logger: Any = get_logger()

    @abstractmethod
    async def initialize(self) -> None: ...

    @abstractmethod
    async def close(self) -> None: ...

    @abstractmethod
    async def health_check(self) -> bool: ...
