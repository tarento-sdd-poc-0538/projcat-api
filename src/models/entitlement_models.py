"""Caller identity facts used to decide tiers."""

from pydantic import BaseModel, Field


class CallerState(BaseModel):
    """Who the caller is right now, from the directory (never from token claims, TDD 3.7).

    An unknown user is reported as `employed=False`, same as an exited one.
    """

    user_id: str = Field(min_length=1)
    display_name: str | None = None
    employed: bool
    is_admin: bool = False
    is_leadership: bool = False
