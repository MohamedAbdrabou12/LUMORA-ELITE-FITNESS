import uuid
from datetime import datetime

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.contact.models import ContactMessage
from app.modules.leads.models import Lead


class ContactRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def count_since_by_ip(self, ip_hash: bytes, since: datetime) -> int:
        count = await self.session.scalar(
            select(func.count())
            .select_from(ContactMessage)
            .where(ContactMessage.ip_hash == ip_hash, ContactMessage.created_at >= since)
        )
        return int(count or 0)

    async def count_since_by_email(self, email_normalized: str, since: datetime) -> int:
        count = await self.session.scalar(
            select(func.count())
            .select_from(ContactMessage)
            .join(Lead, Lead.id == ContactMessage.lead_id)
            .where(Lead.email_normalized == email_normalized, ContactMessage.created_at >= since)
        )
        return int(count or 0)

    async def same_message_since(self, lead_id: uuid.UUID, message: str, since: datetime) -> bool:
        found = await self.session.scalar(
            select(ContactMessage.id)
            .where(
                ContactMessage.lead_id == lead_id,
                ContactMessage.message == message,
                ContactMessage.created_at >= since,
            )
            .limit(1)
        )
        return found is not None
