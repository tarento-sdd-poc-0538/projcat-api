"""ORM tables for audit and denial logs. The audit table is append-only (ADR-004)."""

import uuid
from datetime import datetime

from sqlalchemy import DDL, BigInteger, DateTime, Identity, String, Uuid, event, func
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column

from src.database.postgres.schema.base import Base

type JsonScalar = str | int | float | bool | None

# Rejects UPDATE/DELETE/TRUNCATE for every role including the table owner. Mirrored literally in
# the generated revision (autogenerate does not emit triggers). Privilege REVOKEs are deploy-time.
APPEND_ONLY_FUNCTION_SQL = """
CREATE FUNCTION audit_log_reject_change() RETURNS trigger AS $$
BEGIN
    RAISE EXCEPTION 'audit_log is append-only';
END;
$$ LANGUAGE plpgsql
"""
APPEND_ONLY_ROW_TRIGGER_SQL = """
CREATE TRIGGER audit_log_append_only_row BEFORE UPDATE OR DELETE ON audit_log
FOR EACH ROW EXECUTE FUNCTION audit_log_reject_change()
"""
APPEND_ONLY_TRUNCATE_TRIGGER_SQL = """
CREATE TRIGGER audit_log_append_only_truncate BEFORE TRUNCATE ON audit_log
FOR EACH STATEMENT EXECUTE FUNCTION audit_log_reject_change()
"""


class AuditLogSchema(Base):
    __tablename__ = "audit_log"

    id: Mapped[int] = mapped_column(BigInteger, Identity(), primary_key=True)
    occurred_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now(), index=True
    )
    actor_id: Mapped[str] = mapped_column(String(200), nullable=False, index=True)
    event_type: Mapped[str] = mapped_column(String(100), nullable=False, index=True)
    # No foreign key: an audit row outlives any change to the project table.
    project_id: Mapped[uuid.UUID | None] = mapped_column(Uuid, index=True)
    subject: Mapped[str | None] = mapped_column(String(300))
    before: Mapped[dict[str, JsonScalar] | None] = mapped_column(JSONB)
    after: Mapped[dict[str, JsonScalar] | None] = mapped_column(JSONB)


for _statement in (
    APPEND_ONLY_FUNCTION_SQL,
    APPEND_ONLY_ROW_TRIGGER_SQL,
    APPEND_ONLY_TRUNCATE_TRIGGER_SQL,
):
    event.listen(AuditLogSchema.__table__, "after_create", DDL(_statement))


class DenialLogSchema(Base):
    __tablename__ = "denial_log"

    id: Mapped[int] = mapped_column(BigInteger, Identity(), primary_key=True)
    occurred_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now(), index=True
    )
    caller_id: Mapped[str | None] = mapped_column(String(200), index=True)
    project_id: Mapped[uuid.UUID | None] = mapped_column(Uuid, index=True)
    requested_tier: Mapped[str | None] = mapped_column(String(20))
    reason: Mapped[str] = mapped_column(String(40), nullable=False)
