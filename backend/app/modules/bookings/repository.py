import uuid
from datetime import datetime

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.bookings.models import Booking
from app.modules.leads.models import Lead


class BookingRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def count_since_by_ip(self, ip_hash: bytes, since: datetime) -> int:
        count = await self.session.scalar(
            select(func.count())
            .select_from(Booking)
            .where(Booking.ip_hash == ip_hash, Booking.created_at >= since)
        )
        return int(count or 0)

    async def count_since_by_email(self, email_normalized: str, since: datetime) -> int:
        count = await self.session.scalar(
            select(func.count())
            .select_from(Booking)
            .join(Lead, Lead.id == Booking.lead_id)
            .where(Lead.email_normalized == email_normalized, Booking.created_at >= since)
        )
        return int(count or 0)

    async def oldest_since_by_email(
        self, email_normalized: str, since: datetime
    ) -> datetime | None:
        return await self.session.scalar(
            select(func.min(Booking.created_at))
            .join(Lead, Lead.id == Booking.lead_id)
            .where(Lead.email_normalized == email_normalized, Booking.created_at >= since)
        )

    async def by_idempotency_key(self, lead_id: uuid.UUID, key: str) -> Booking | None:
        return await self.session.scalar(
            select(Booking).where(Booking.lead_id == lead_id, Booking.idempotency_key == key)
        )

    async def recent_duplicate(
        self,
        lead_id: uuid.UUID,
        package_id: uuid.UUID | None,
        fitness_goal: str,
        since: datetime,
    ) -> Booking | None:
        return await self.session.scalar(
            select(Booking)
            .where(
                Booking.lead_id == lead_id,
                Booking.package_id.is_(None)
                if package_id is None
                else Booking.package_id == package_id,
                Booking.fitness_goal == fitness_goal,
                Booking.created_at >= since,
            )
            .order_by(Booking.created_at.desc())
            .limit(1)
        )

    async def reference_exists(self, reference: str) -> bool:
        found = await self.session.scalar(select(Booking.id).where(Booking.reference == reference))
        return found is not None
