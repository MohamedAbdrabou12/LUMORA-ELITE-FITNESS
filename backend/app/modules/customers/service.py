from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import Settings
from app.core.errors import NotFoundError
from app.db.session import transaction
from app.modules.audit.service import record
from app.modules.customers.repository import CustomerRepository
from app.modules.customers.schemas import (
    BookingPackage,
    ConsentPreferences,
    MyBooking,
    ProfileOut,
    ProfileUpdate,
)
from app.modules.leads.models import MarketingConsent
from app.modules.users.models import User

CHANNELS = ("email", "whatsapp", "phone")


def profile(user: User) -> ProfileOut:
    return ProfileOut(
        id=user.id,
        full_name=user.full_name,
        email=user.email,
        phone=user.phone_e164,
        roles=sorted(r.name for r in user.roles),
    )


class CustomerService:
    def __init__(self, session: AsyncSession, settings: Settings) -> None:
        self.session = session
        self.settings = settings
        self.repo = CustomerRepository(session)

    async def update_profile(
        self, user: User, changes: ProfileUpdate, ip_hash: bytes
    ) -> ProfileOut:
        fields = changes.model_dump(exclude_none=True)
        if not fields:
            return profile(user)
        async with transaction(self.session):
            if "full_name" in fields:
                user.full_name = fields["full_name"]
            if "phone" in fields:
                user.phone_e164 = fields["phone"]
            # Field names only; values are personal data and stay out of the audit log.
            record(
                self.session,
                "user.profile_updated",
                "user",
                user.id,
                actor_user_id=user.id,
                ip_hash=ip_hash,
                metadata={"fields": sorted(fields)},
            )
        return profile(user)

    async def bookings(self, user: User) -> list[MyBooking]:
        return [
            MyBooking(
                reference=b.reference,
                status=b.status,
                created_at=b.created_at,
                package=BookingPackage(code=p.code, name=p.name, tier_label=p.tier_label)
                if p is not None
                else None,
                fitness_goal=b.fitness_goal,
                training_location_type=b.training_location_type,
                emirate=b.emirate,
                area=b.area,
                preferred_schedule=b.preferred_schedule,
            )
            for b, p in await self.repo.bookings(user)
        ]

    async def consents(self, user: User) -> ConsentPreferences:
        current = await self.repo.current_consents(user)
        return ConsentPreferences(**{c: current.get(c, False) for c in CHANNELS})

    async def update_consents(
        self, user: User, wanted: ConsentPreferences, ip_hash: bytes
    ) -> ConsentPreferences:
        async with transaction(self.session):
            lead_ids = await self.repo.lead_ids(user)
            if not lead_ids:
                raise NotFoundError("There are no marketing preferences to manage yet.")
            current = await self.repo.current_consents(user)
            for channel, granted in wanted.model_dump().items():
                if current.get(channel, False) == granted and channel in current:
                    continue
                for lead_id in lead_ids:
                    self.session.add(
                        MarketingConsent(
                            lead_id=lead_id,
                            channel=channel,
                            granted=granted,
                            consent_text_version=self.settings.consent_text_version,
                            source="dashboard",
                            ip_hash=ip_hash,
                        )
                    )
            record(
                self.session,
                "consent.updated",
                "user",
                user.id,
                actor_user_id=user.id,
                ip_hash=ip_hash,
                metadata=wanted.model_dump(),
            )
        return wanted
