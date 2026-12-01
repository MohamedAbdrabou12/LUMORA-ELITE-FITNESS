import uuid

from sqlalchemy import func, or_, select
from sqlalchemy.dialects.postgresql import distinct_on
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.leads.models import Lead, MarketingConsent


class LeadRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def lock_identity(self, email_normalized: str) -> None:
        """Serialize concurrent submissions for the same email until the transaction ends.
        FOR UPDATE cannot lock a lead row that doesn't exist yet; this closes that race."""
        await self.session.execute(
            select(func.pg_advisory_xact_lock(func.hashtextextended(email_normalized, 0)))
        )

    async def find_for_update(self, email_normalized: str, phone_e164: str) -> Lead | None:
        """Oldest lead matching email OR phone, row-locked for the rest of the transaction."""
        return await self.session.scalar(
            select(Lead)
            .where(or_(Lead.email_normalized == email_normalized, Lead.phone_e164 == phone_e164))
            .order_by(Lead.created_at)
            .limit(1)
            .with_for_update()
        )

    async def current_consents(self, lead_id: uuid.UUID) -> dict[str, bool]:
        rows = await self.session.execute(
            select(MarketingConsent.channel, MarketingConsent.granted)
            .where(MarketingConsent.lead_id == lead_id)
            .order_by(MarketingConsent.channel, MarketingConsent.created_at.desc())
            .ext(distinct_on(MarketingConsent.channel))
        )
        return dict(rows.tuples())
