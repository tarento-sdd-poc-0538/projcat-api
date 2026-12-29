"""Authenticated-caller context built from a verified token."""

from pydantic import BaseModel, Field


class AuthContext(BaseModel):
    """Identity of the caller. Only `user_id` is consumed (TDD 3.7, single-tenant).

    `tenant_id` and `role` exist for platform-contract parity; they are never populated
    from the token and no code path reads them.
    """

    user_id: str = Field(min_length=1)
    tenant_id: str | None = None
    role: str | None = None
