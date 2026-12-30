"""Audit persistence (ADR-004): append inside the caller's transaction; read for admins."""

from sqlalchemy import select
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.ext.asyncio import AsyncSession

from src.database.postgres.schema.audit_schema import AuditLogSchema
from src.exceptions.audit_exceptions import AuditWriteError
from src.models.audit_models import (
    AuditEntry,
    AuditEntryDraft,
    AuditEventType,
    AuditQuery,
    AuditSnapshot,
)


def _snapshot(values: dict[str, str | int | float | bool | None] | None) -> AuditSnapshot | None:
    return AuditSnapshot(values=values) if values is not None else None


def _to_entry(row: AuditLogSchema) -> AuditEntry:
    return AuditEntry(
        id=row.id,
        occurred_at=row.occurred_at,
        actor_id=row.actor_id,
        event_type=AuditEventType(row.event_type),
        project_id=row.project_id,
        subject=row.subject,
        before=_snapshot(row.before),
        after=_snapshot(row.after),
    )


class AuditRepository:
    async def append(self, session: AsyncSession, draft: AuditEntryDraft) -> AuditEntry:
        """Insert one entry in the caller's session; failure aborts the business transaction."""
        row = AuditLogSchema(
            actor_id=draft.actor_id,
            event_type=draft.event_type.value,
            project_id=draft.project_id,
            subject=draft.subject,
            before=draft.before.values if draft.before is not None else None,
            after=draft.after.values if draft.after is not None else None,
        )
        try:
            session.add(row)
            await session.flush()
        except SQLAlchemyError as exc:
            raise AuditWriteError("Audit entry could not be written") from exc
        await session.refresh(row)
        return _to_entry(row)

    async def list_entries(self, session: AsyncSession, query: AuditQuery) -> list[AuditEntry]:
        """Newest first. Filters combine with AND; there is no update or delete path."""
        statement = select(AuditLogSchema)
        if query.project_id is not None:
            statement = statement.where(AuditLogSchema.project_id == query.project_id)
        if query.event_type is not None:
            statement = statement.where(AuditLogSchema.event_type == query.event_type.value)
        if query.actor_id is not None:
            statement = statement.where(AuditLogSchema.actor_id == query.actor_id)
        if query.occurred_from is not None:
            statement = statement.where(AuditLogSchema.occurred_at >= query.occurred_from)
        if query.occurred_to is not None:
            statement = statement.where(AuditLogSchema.occurred_at <= query.occurred_to)
        statement = (
            statement.order_by(AuditLogSchema.occurred_at.desc(), AuditLogSchema.id.desc())
            .limit(query.limit)
            .offset(query.offset)
        )
        return [_to_entry(row) for row in await session.scalars(statement)]
