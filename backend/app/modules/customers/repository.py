"""Customer-scoped queries. Every query filters by ownership (IDOR protection)."""

import uuid
from collections.abc import Sequence

from sqlalchemy import ColumnElement, or_, select
from sqlalchemy.dialects.postgresql import distinct_on
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.bookings.models import Booking
from app.modules.leads.models import Lead, MarketingConsent
from app.modules.packages.models import Package
from app.modules.users.models import User


def owned_lead(user: User) -> ColumnElement[bool]:
    """A lead is the user's if linked to the account or matching the *verified* email.
    Never by phone: anyone could have typed someone else's number."""
    return or_(Lead.user_id == user.id, Lead.email_normalized == user.email_normalized)


class CustomerRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def bookings(self, user: User) -> Sequence[tuple[Booking, Package | None]]:
        rows = await self.session.execute(
            select(Booking, Package)
            .join(Lead, Lead.id == Booking.lead_id)
            .outerjoin(Package, Package.id == Booking.package_id)
            .where(owned_lead(user))
            .order_by(Booking.created_at.desc())
            .limit(100)
        )
        return [(booking, package) for booking, package in rows.all()]

    async def lead_ids(self, user: User) -> list[uuid.UUID]:
        return list((await self.session.scalars(select(Lead.id).where(owned_lead(user)))).all())

    async def current_consents(self, user: User) -> dict[str, bool]:
        """Latest choice per channel across all of the user's leads."""
        rows = await self.session.execute(
            select(MarketingConsent.channel, MarketingConsent.granted)
            .join(Lead, Lead.id == MarketingConsent.lead_id)
            .where(owned_lead(user))
            .order_by(MarketingConsent.channel, MarketingConsent.created_at.desc())
            .ext(distinct_on(MarketingConsent.channel))
        )
        return dict(rows.all())
