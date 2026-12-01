"""Training package catalogue (seeded from the official brochure; ADR-006)."""

import uuid

from sqlalchemy import (
    Boolean,
    CheckConstraint,
    ForeignKey,
    Integer,
    SmallInteger,
    String,
    Text,
    UniqueConstraint,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base, TimestampMixin, UUIDPrimaryKeyMixin


class Package(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "packages"
    __table_args__ = (
        CheckConstraint("sessions > 0", name="sessions_positive"),
        CheckConstraint("validity_days > 0", name="validity_positive"),
        CheckConstraint("price_per_session_minor > 0", name="per_session_positive"),
        # Guards against price drift: the total must always equal sessions x per-session price.
        CheckConstraint(
            "price_minor = sessions * price_per_session_minor", name="total_matches_sessions"
        ),
        CheckConstraint("currency ~ '^[A-Z]{3}$'", name="currency_iso4217"),
    )

    code: Mapped[str] = mapped_column(String(32), unique=True)
    name: Mapped[str] = mapped_column(String(64))
    tier_label: Mapped[str] = mapped_column(String(64))
    sessions: Mapped[int] = mapped_column(SmallInteger)
    validity_days: Mapped[int] = mapped_column(SmallInteger)
    price_minor: Mapped[int] = mapped_column(Integer)
    price_per_session_minor: Mapped[int] = mapped_column(Integer)
    currency: Mapped[str] = mapped_column(String(3), default="AED", server_default="AED")
    ideal_for: Mapped[str] = mapped_column(Text, default="", server_default="")
    is_most_popular: Mapped[bool] = mapped_column(Boolean, default=False, server_default="false")
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, server_default="true")
    display_order: Mapped[int] = mapped_column(SmallInteger, default=0, server_default="0")

    features: Mapped[list["PackageFeature"]] = relationship(
        back_populates="package",
        order_by="PackageFeature.position",
        cascade="all, delete-orphan",
        lazy="selectin",
    )


class PackageFeature(UUIDPrimaryKeyMixin, Base):
    __tablename__ = "package_features"
    __table_args__ = (UniqueConstraint("package_id", "position"),)

    package_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("packages.id", ondelete="CASCADE"))
    position: Mapped[int] = mapped_column(SmallInteger)
    label: Mapped[str] = mapped_column(String(160))
    # Brochure text is stored verbatim; claims awaiting verification (e.g. trainer
    # certification, OQ-03) are kept private until an admin publishes them.
    is_public: Mapped[bool] = mapped_column(Boolean, default=True, server_default="true")

    package: Mapped[Package] = relationship(back_populates="features")
