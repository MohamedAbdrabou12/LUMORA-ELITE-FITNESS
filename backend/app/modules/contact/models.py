"""Messages sent through the public contact form. Each one belongs to a lead."""

import uuid

from sqlalchemy import CheckConstraint, ForeignKey, Index, LargeBinary, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base, TimestampMixin, UUIDPrimaryKeyMixin

CONTACT_STATUSES = ("new", "handled")
MESSAGE_MIN_LENGTH = 10
MESSAGE_MAX_LENGTH = 2000


class ContactMessage(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "contact_messages"
    __table_args__ = (
        CheckConstraint(f"status IN {CONTACT_STATUSES!r}", name="status_valid"),
        CheckConstraint(
            f"char_length(message) BETWEEN {MESSAGE_MIN_LENGTH} AND {MESSAGE_MAX_LENGTH}",
            name="message_len",
        ),
        Index("ix_contact_messages_status_created", "status", "created_at"),
        Index("ix_contact_messages_ip_hash_created", "ip_hash", "created_at"),
    )

    lead_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("leads.id", ondelete="CASCADE"), index=True
    )
    message: Mapped[str] = mapped_column(Text)
    status: Mapped[str] = mapped_column(String(16), default="new", server_default="new")
    ip_hash: Mapped[bytes | None] = mapped_column(LargeBinary(32))
