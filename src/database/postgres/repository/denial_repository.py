"""Denial persistence (REQ-38). Own transaction; a failed write is logged, never raised."""

from sqlalchemy.exc import SQLAlchemyError

from src.database.postgres.schema.audit_schema import DenialLogSchema
from src.infra_services.postgres_service import PostgresSessionFactory
from src.logging.setup_logging import get_logger
from src.models.audit_models import DenialEntryDraft


class DenialRepository:
    async def record(
        self, session_factory: PostgresSessionFactory, draft: DenialEntryDraft
    ) -> bool:
        """Write one denial entry in its own transaction. Returns False (and logs ERROR) on failure.

        This is the single documented swallow (TDD 6, FF-04b): it concerns the log only. The access
        decision has already been made and the response is not changed by this outcome.
        """
        try:
            async with session_factory() as session:
                session.add(
                    DenialLogSchema(
                        caller_id=draft.caller_id,
                        project_id=draft.project_id,
                        requested_tier=(
                            draft.requested_tier.value if draft.requested_tier is not None else None
                        ),
                        reason=draft.reason.value,
                    )
                )
        except (SQLAlchemyError, OSError) as exc:
            get_logger().error(
                "Denial entry could not be written",
                event_type="denial",
                actor_id=draft.caller_id,
                project_id=str(draft.project_id) if draft.project_id else None,
                error_type=type(exc).__name__,
            )
            return False
        return True
