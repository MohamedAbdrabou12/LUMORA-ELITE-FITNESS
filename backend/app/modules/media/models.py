"""Approved media and customer stories.

Every image/video goes through an explicit approval workflow before it can be published.
Real-customer media additionally requires a consent reference (stored outside this system).
"""

import uuid
from datetime import datetime
from typing import Any

from sqlalchemy import (
    Boolean,
    CheckConstraint,
    DateTime,
    ForeignKey,
    Integer,
    SmallInteger,
    String,
    Text,
)
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base, TimestampMixin, UUIDPrimaryKeyMixin

MEDIA_KINDS = ("image", "video")
APPROVAL_STATUSES = ("pending", "approved", "rejected")
MEDIA_SOURCES = ("customer", "licensed_stock", "brand", "sample")


def _in(column: str, values: tuple[str, ...]) -> str:
    return f"{column} IN {values!r}"


class MediaAsset(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "media_assets"
    __table_args__ = (
        CheckConstraint(_in("kind", MEDIA_KINDS), name="kind_valid"),
        CheckConstraint(_in("approval_status", APPROVAL_STATUSES), name="approval_valid"),
        CheckConstraint(_in("source", MEDIA_SOURCES), name="source_valid"),
        # Customer media can only be approved with a recorded consent reference.
        CheckConstraint(
            "NOT (source = 'customer' AND approval_status = 'approved')"
            " OR (consent_reference IS NOT NULL AND consent_obtained_at IS NOT NULL)",
            name="customer_media_needs_consent",
        ),
        CheckConstraint(
            "approval_status <> 'approved' OR (approved_at IS NOT NULL)",
            name="approved_has_timestamp",
        ),
    )

    kind: Mapped[str] = mapped_column(String(8))
    source: Mapped[str] = mapped_column(String(16))
    storage_key: Mapped[str] = mapped_column(String(512), unique=True)
    alt_text: Mapped[str] = mapped_column(String(300), default="", server_default="")
    width: Mapped[int | None] = mapped_column(Integer)
    height: Mapped[int | None] = mapped_column(Integer)
    license_note: Mapped[str | None] = mapped_column(String(500))
    consent_reference: Mapped[str | None] = mapped_column(String(200))
    consent_obtained_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    approval_status: Mapped[str] = mapped_column(
        String(16), default="pending", server_default="pending", index=True
    )
    approved_by_id: Mapped[uuid.UUID | None] = mapped_column(
        ForeignKey("users.id", ondelete="SET NULL")
    )
    approved_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    review_note: Mapped[str | None] = mapped_column(String(500))


class Testimonial(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "testimonials"
    __table_args__ = (
        CheckConstraint(
            "is_sample OR (consent_reference IS NOT NULL AND consent_obtained_at IS NOT NULL)",
            name="real_story_needs_consent",
        ),
    )

    display_name: Mapped[str] = mapped_column(String(80))
    is_sample: Mapped[bool] = mapped_column(Boolean, default=False, server_default="false")
    goal: Mapped[str | None] = mapped_column(String(200))
    duration_label: Mapped[str | None] = mapped_column(String(64))
    story: Mapped[str] = mapped_column(Text, default="", server_default="")
    verified_results: Mapped[dict[str, Any]] = mapped_column(
        JSONB, default=dict, server_default="{}"
    )
    package_id: Mapped[uuid.UUID | None] = mapped_column(
        ForeignKey("packages.id", ondelete="SET NULL")
    )
    trainer_id: Mapped[uuid.UUID | None] = mapped_column(
        ForeignKey("trainers.id", ondelete="SET NULL")
    )
    before_media_id: Mapped[uuid.UUID | None] = mapped_column(
        ForeignKey("media_assets.id", ondelete="RESTRICT")
    )
    after_media_id: Mapped[uuid.UUID | None] = mapped_column(
        ForeignKey("media_assets.id", ondelete="RESTRICT")
    )
    consent_reference: Mapped[str | None] = mapped_column(String(200))
    consent_obtained_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    is_published: Mapped[bool] = mapped_column(Boolean, default=False, server_default="false")
    display_order: Mapped[int] = mapped_column(SmallInteger, default=0, server_default="0")
