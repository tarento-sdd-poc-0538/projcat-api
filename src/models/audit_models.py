"""Audit (REQ-37) and denial (REQ-38) entries."""

import uuid
from datetime import datetime
from enum import StrEnum

from pydantic import BaseModel, Field

from src.models.project_models import TierType

type AuditScalar = str | int | float | bool | None


class AuditEventType(StrEnum):
    """Events REQ-37 requires to be audited. Waves add emitters; the vocabulary is closed here."""

    COMMERCIAL_FIELD_CHANGE = "commercial_field_change"
    CONFIDENTIAL_FLAG_CHANGE = "confidential_flag_change"
    LEADERSHIP_GRANT = "leadership_grant"
    LEADERSHIP_REVOKE = "leadership_revoke"
    OWNER_REASSIGNMENT = "owner_reassignment"
    LEADERSHIP_APPROVAL = "leadership_approval"
    LEADERSHIP_DENIAL = "leadership_denial"
    LEADERSHIP_WITHDRAWAL = "leadership_withdrawal"
    PLANNED_END_DATE_CHANGE = "planned_end_date_change"
    POST_CLOSURE_TEAM_CHANGE = "post_closure_team_change"
    HANDOVER_EDIT = "handover_edit"
    VALUE_LIST_RETIRE_OR_MERGE = "value_list_retire_or_merge"
    ADMIN_COMPLETED_HANDOVER = "admin_completed_handover"


class AuditSnapshot(BaseModel):
    """Before/after values of an audited change (JSONB payload shape)."""

    values: dict[str, AuditScalar] = Field(default_factory=dict[str, AuditScalar])


class AuditEntryDraft(BaseModel):
    actor_id: str = Field(min_length=1)
    event_type: AuditEventType
    project_id: uuid.UUID | None = None
    subject: str | None = None
    before: AuditSnapshot | None = None
    after: AuditSnapshot | None = None


class AuditEntry(AuditEntryDraft):
    id: int
    occurred_at: datetime


class AuditQuery(BaseModel):
    """Filters for the admin audit read (TDD 3.6); every filter is optional."""

    project_id: uuid.UUID | None = None
    event_type: AuditEventType | None = None
    actor_id: str | None = None
    occurred_from: datetime | None = None
    occurred_to: datetime | None = None
    limit: int = Field(default=50, ge=1, le=200)
    offset: int = Field(default=0, ge=0)


class DenialReasonType(StrEnum):
    ABOVE_TIER = "above_tier"
    NOT_EMPLOYED = "not_employed"
    UNAUTHENTICATED = "unauthenticated"
    NOT_ADMIN = "not_admin"


class DenialEntryDraft(BaseModel):
    caller_id: str | None = None
    project_id: uuid.UUID | None = None
    requested_tier: TierType | None = None
    reason: DenialReasonType


class DenialEntry(DenialEntryDraft):
    id: int
    occurred_at: datetime


class AuditPage(BaseModel):
    items: list[AuditEntry]
    limit: int
    offset: int
