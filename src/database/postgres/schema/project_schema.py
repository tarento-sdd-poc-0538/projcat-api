"""ORM table for projects. Imported only by repositories and `postgres_migrations/env.py`."""

import uuid
from datetime import date, datetime

from sqlalchemy import Boolean, Date, DateTime, Integer, String, Text, Uuid
from sqlalchemy.dialects.postgresql import ARRAY
from sqlalchemy.orm import Mapped, mapped_column

from src.database.postgres.schema.base import Base


class ProjectSchema(Base):
    __tablename__ = "projects"

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True)
    name: Mapped[str] = mapped_column(String(300), nullable=False)
    client_name: Mapped[str] = mapped_column(String(300), nullable=False)
    client_descriptor: Mapped[str | None] = mapped_column(String(300))
    is_confidential: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    domains: Mapped[list[str]] = mapped_column(ARRAY(String(200)), nullable=False)
    industry: Mapped[str] = mapped_column(String(200), nullable=False)
    tech_stack: Mapped[list[str]] = mapped_column(ARRAY(String(200)), nullable=False)
    start_date: Mapped[date | None] = mapped_column(Date)
    start_date_marker: Mapped[str] = mapped_column(String(20), nullable=False)
    status: Mapped[str] = mapped_column(String(20), nullable=False, index=True)
    owner_id: Mapped[str] = mapped_column(String(200), nullable=False, index=True)
    custodian_id: Mapped[str | None] = mapped_column(String(200))
    planned_end_date: Mapped[date | None] = mapped_column(Date)
    actual_end_date: Mapped[date | None] = mapped_column(Date)
    actual_end_date_marker: Mapped[str] = mapped_column(String(20), nullable=False)
    last_confirmed_on: Mapped[date | None] = mapped_column(Date)
    reusable_as_reference: Mapped[str | None] = mapped_column(String(20))
    architecture_summary: Mapped[str | None] = mapped_column(Text)
    contract_type: Mapped[str | None] = mapped_column(String(200))
    contract_value_band: Mapped[str | None] = mapped_column(String(200))
    billing_model: Mapped[str | None] = mapped_column(String(200))
    commercial_contact: Mapped[str | None] = mapped_column(String(300))
    # ADR-005: integer concurrency marker, compare-and-set by the repository (W3 writes).
    version: Mapped[int] = mapped_column(Integer, nullable=False, default=1)
    # FF-14 / AF-3: back-filled marker and handover-completion timestamp.
    is_back_filled: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    handover_completed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    last_edited_by: Mapped[str | None] = mapped_column(String(200))
    last_edited_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
