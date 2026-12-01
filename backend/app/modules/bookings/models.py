"""Booking requests: one row per submission. Never 'confirmed' until staff confirm it."""

import uuid
from typing import Any

from sqlalchemy import CheckConstraint, ForeignKey, LargeBinary, String, Text, UniqueConstraint
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base, TimestampMixin, UUIDPrimaryKeyMixin
from app.modules.leads.domain import EMIRATES

BOOKING_STATUSES = ("submitted", "in_review", "confirmed", "cancelled")
LOCATION_TYPES = ("home", "residential_gym", "outdoor", "undecided")
FITNESS_GOALS = ("weight_loss", "strength", "mobility", "general_fitness", "other")


def _in(column: str, values: tuple[str, ...]) -> str:
    return f"{column} IN {values!r}"


class Booking(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "bookings"
    __table_args__ = (
        CheckConstraint(_in("status", BOOKING_STATUSES), name="status_valid"),
        CheckConstraint(_in("training_location_type", LOCATION_TYPES), name="location_valid"),
        CheckConstraint(_in("fitness_goal", FITNESS_GOALS), name="goal_valid"),
        CheckConstraint(f"emirate IS NULL OR {_in('emirate', EMIRATES)}", name="emirate_valid"),
        CheckConstraint("notes IS NULL OR char_length(notes) <= 1000", name="notes_len"),
        UniqueConstraint("lead_id", "idempotency_key"),
    )

    reference: Mapped[str] = mapped_column(String(16), unique=True)
    lead_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("leads.id", ondelete="CASCADE"), index=True
    )
    package_id: Mapped[uuid.UUID | None] = mapped_column(
        ForeignKey("packages.id", ondelete="RESTRICT"), index=True
    )
    fitness_goal: Mapped[str] = mapped_column(String(32))
    preferred_schedule: Mapped[dict[str, Any]] = mapped_column(
        JSONB, default=dict, server_default="{}"
    )
    training_location_type: Mapped[str] = mapped_column(
        String(32), default="undecided", server_default="undecided"
    )
    emirate: Mapped[str | None] = mapped_column(String(32))
    area: Mapped[str | None] = mapped_column(String(120))
    notes: Mapped[str | None] = mapped_column(Text)
    status: Mapped[str] = mapped_column(String(16), default="submitted", server_default="submitted")
    utm: Mapped[dict[str, Any]] = mapped_column(JSONB, default=dict, server_default="{}")
    referrer: Mapped[str | None] = mapped_column(String(2048))
    landing_page: Mapped[str | None] = mapped_column(String(2048))
    idempotency_key: Mapped[str | None] = mapped_column(String(64))
    ip_hash: Mapped[bytes | None] = mapped_column(LargeBinary(32))
