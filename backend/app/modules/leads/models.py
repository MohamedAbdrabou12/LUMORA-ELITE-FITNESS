"""Leads (one per person), consent ledger and internal notes."""

import uuid
from datetime import datetime
from typing import Any

from sqlalchemy import (
    Boolean,
    CheckConstraint,
    DateTime,
    Enum,
    ForeignKey,
    Index,
    LargeBinary,
    String,
    Text,
)
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base, CreatedAtMixin, TimestampMixin, UUIDPrimaryKeyMixin
from app.modules.leads.domain import EMIRATES, LeadStatus

CONSENT_CHANNELS = ("email", "whatsapp", "phone")


def _in(column: str, values: tuple[str, ...]) -> str:
    return f"{column} IN {values!r}"


lead_status_enum = Enum(
    LeadStatus,
    name="lead_status",
    values_callable=lambda e: [m.value for m in e],
)


class Lead(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "leads"
    __table_args__ = (
        CheckConstraint(f"emirate IS NULL OR {_in('emirate', EMIRATES)}", name="emirate_valid"),
        CheckConstraint("country ~ '^[A-Z]{2}$'", name="country_iso3166"),
        Index("ix_leads_status_created", "status", "created_at"),
    )

    user_id: Mapped[uuid.UUID | None] = mapped_column(
        ForeignKey("users.id", ondelete="SET NULL"), index=True
    )
    full_name: Mapped[str] = mapped_column(String(120))
    email: Mapped[str] = mapped_column(String(254))
    email_normalized: Mapped[str] = mapped_column(String(254), index=True)
    phone_e164: Mapped[str] = mapped_column(String(20), index=True)
    country: Mapped[str] = mapped_column(String(2), default="AE", server_default="AE")
    emirate: Mapped[str | None] = mapped_column(String(32), index=True)
    area: Mapped[str | None] = mapped_column(String(120))
    status: Mapped[LeadStatus] = mapped_column(
        lead_status_enum, default=LeadStatus.NEW, server_default=LeadStatus.NEW.value
    )
    assigned_trainer_id: Mapped[uuid.UUID | None] = mapped_column(
        ForeignKey("trainers.id", ondelete="SET NULL"), index=True
    )
    first_source: Mapped[str | None] = mapped_column(String(64))
    first_utm: Mapped[dict[str, Any]] = mapped_column(JSONB, default=dict, server_default="{}")
    first_referrer: Mapped[str | None] = mapped_column(String(2048))
    first_landing_page: Mapped[str | None] = mapped_column(String(2048))
    lost_reason: Mapped[str | None] = mapped_column(String(500))
    converted_package_id: Mapped[uuid.UUID | None] = mapped_column(
        ForeignKey("packages.id", ondelete="RESTRICT"), index=True
    )
    status_changed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))


class MarketingConsent(UUIDPrimaryKeyMixin, CreatedAtMixin, Base):
    """Append-only. The current consent per channel is the latest row."""

    __tablename__ = "marketing_consents"
    __table_args__ = (
        CheckConstraint(_in("channel", CONSENT_CHANNELS), name="channel_valid"),
        Index("ix_marketing_consents_lead_channel_created", "lead_id", "channel", "created_at"),
    )

    lead_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("leads.id", ondelete="CASCADE"))
    channel: Mapped[str] = mapped_column(String(16))
    granted: Mapped[bool] = mapped_column(Boolean)
    consent_text_version: Mapped[str] = mapped_column(String(32))
    source: Mapped[str] = mapped_column(String(32))
    ip_hash: Mapped[bytes | None] = mapped_column(LargeBinary(32))


class AdminNote(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "admin_notes"
    __table_args__ = (CheckConstraint("char_length(body) BETWEEN 1 AND 4000", name="body_len"),)

    lead_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("leads.id", ondelete="CASCADE"), index=True
    )
    author_id: Mapped[uuid.UUID | None] = mapped_column(
        ForeignKey("users.id", ondelete="SET NULL"), index=True
    )
    body: Mapped[str] = mapped_column(Text)
