"""Health route response models."""

from pydantic import BaseModel


class HealthResponse(BaseModel):
    status: str
