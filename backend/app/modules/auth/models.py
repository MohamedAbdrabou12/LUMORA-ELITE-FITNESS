"""Email one-time passcodes. Codes are stored only as keyed hashes."""

from datetime import datetime

from sqlalchemy import CheckConstraint, DateTime, Index, LargeBinary, SmallInteger, String
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base, CreatedAtMixin, UUIDPrimaryKeyMixin

OTP_PURPOSES = ("login", "signup", "email_change")


class OtpCode(UUIDPrimaryKeyMixin, CreatedAtMixin, Base):
    __tablename__ = "otp_codes"
    __table_args__ = (
        CheckConstraint(f"purpose IN {OTP_PURPOSES!r}", name="purpose_valid"),
        CheckConstraint("attempts >= 0", name="attempts_non_negative"),
        Index("ix_otp_codes_email_created", "email_normalized", "created_at"),
    )

    email_normalized: Mapped[str] = mapped_column(String(254))
    purpose: Mapped[str] = mapped_column(String(16))
    code_hash: Mapped[bytes] = mapped_column(LargeBinary(32))
    attempts: Mapped[int] = mapped_column(SmallInteger, default=0, server_default="0")
    expires_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    consumed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    ip_hash: Mapped[bytes | None] = mapped_column(LargeBinary(32))
