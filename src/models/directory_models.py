"""Directory (SSO) data as consumed by this service: employment and admin-group state only."""

from pydantic import BaseModel, Field


class DirectoryUser(BaseModel):
    """One employee as the directory reports them. Never logged (logging-loguru.mdc)."""

    user_id: str = Field(min_length=1)
    display_name: str = Field(min_length=1)
    employed: bool
    is_admin: bool = False
    # POC stand-in: the in-app leadership grant store is W5 (REQ-32), so test identities carry it.
    is_leadership: bool = False


class DirectoryUsersFile(BaseModel):
    """Shape of the config-backed stand-in file (D-1 stand-in)."""

    users: list[DirectoryUser]
