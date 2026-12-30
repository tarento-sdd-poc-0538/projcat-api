"""Project models. `ProjectDetail` is the internal full-detail record (never sent as-is)."""

import uuid
from datetime import date, datetime
from enum import StrEnum

from pydantic import BaseModel, Field, SerializeAsAny


class TierType(StrEnum):
    """Cumulative visibility tiers (ADR-001): Commercial includes Team includes Basic."""

    BASIC = "basic"
    TEAM = "team"
    COMMERCIAL = "commercial"


class ProjectStatusType(StrEnum):
    ACTIVE = "active"
    PAST = "past"


class DateMarkerType(StrEnum):
    """How far a stored date can be trusted (REQ-04): a marker counts as present."""

    EXACT = "exact"
    APPROXIMATE = "approximate"
    UNKNOWN = "unknown"


class ReusableAsReferenceType(StrEnum):
    YES = "yes"
    NO = "no"
    ASK_CLIENT = "ask_client"


class MemberDetail(BaseModel):
    """One membership row: active, rolled-off (history) or final team."""

    user_id: str = Field(min_length=1)
    role: str = Field(min_length=1)
    responsibilities: str | None = None
    started_on: date
    ended_on: date | None = None
    is_final_team: bool = False


class ProjectDetail(BaseModel):
    """Full-detail project record. Repositories return this; only projection output leaves."""

    id: uuid.UUID
    name: str = Field(min_length=1)
    client_name: str = Field(min_length=1)
    client_descriptor: str | None = None
    is_confidential: bool = False
    domains: list[str] = Field(default_factory=list)
    industry: str = Field(min_length=1)
    tech_stack: list[str] = Field(default_factory=list)
    start_date: date | None = None
    start_date_marker: DateMarkerType = DateMarkerType.EXACT
    status: ProjectStatusType
    owner_id: str = Field(min_length=1)
    custodian_id: str | None = None
    planned_end_date: date | None = None
    actual_end_date: date | None = None
    actual_end_date_marker: DateMarkerType = DateMarkerType.EXACT
    last_confirmed_on: date | None = None
    reusable_as_reference: ReusableAsReferenceType | None = None
    architecture_summary: str | None = None
    contract_type: str | None = None
    contract_value_band: str | None = None
    billing_model: str | None = None
    commercial_contact: str | None = None
    version: int = Field(default=1, ge=1)
    is_back_filled: bool = False
    handover_completed_at: datetime | None = None
    last_edited_by: str | None = None
    last_edited_at: datetime | None = None
    members: list[MemberDetail] = Field(default_factory=list[MemberDetail])


class BasicProject(BaseModel):
    """Basic tier: every current employee. `client` is the descriptor for a confidential project."""

    id: uuid.UUID
    name: str
    client: str
    is_confidential: bool
    domains: list[str]
    industry: str
    tech_stack: list[str]
    start_date: date | None
    start_date_marker: DateMarkerType
    status: ProjectStatusType
    owner_id: str
    planned_end_date: date | None
    actual_end_date: date | None
    actual_end_date_marker: DateMarkerType
    last_confirmed_on: date | None
    reusable_as_reference: ReusableAsReferenceType | None


class TeamProject(BasicProject):
    """Team tier = Basic + team content. Team-only fields do not exist on `BasicProject`."""

    client_name: str  # real client name is Team tier (PM-1 default)
    members: list[MemberDetail]
    architecture_summary: str | None
    last_edited_by: str | None
    last_edited_at: datetime | None


class CommercialProject(TeamProject):
    """Commercial tier = Team + commercial fields."""

    contract_type: str | None
    contract_value_band: str | None
    billing_model: str | None
    commercial_contact: str | None


type TierProject = BasicProject | TeamProject | CommercialProject


class ProjectReadResult(BaseModel):
    """One record read: the tier-projected body plus the concurrency version (ETag, ADR-005)."""

    # SerializeAsAny: each item dumps with its own tier class, so no field is added or dropped.
    project: SerializeAsAny[BasicProject]
    version: int


class ProjectPage(BaseModel):
    items: list[SerializeAsAny[BasicProject]]
    limit: int
    offset: int
