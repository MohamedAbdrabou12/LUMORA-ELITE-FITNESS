"""Booking request submission: one transaction for lead, booking, consent and audit."""

import secrets
import time
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta

import structlog
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import Settings
from app.core.errors import AppError, RateLimitedError, ValidationAppError
from app.core.security import normalize_email
from app.modules.audit.service import record
from app.modules.bookings.models import Booking
from app.modules.bookings.repository import BookingRepository
from app.modules.bookings.schemas import BookingCreate
from app.modules.leads.domain import AUTO_BOOKING_REQUESTED_FROM, LeadStatus
from app.modules.leads.models import Lead, MarketingConsent
from app.modules.leads.repository import LeadRepository
from app.modules.packages.repository import PackageRepository

log = structlog.get_logger(__name__)

# Crockford-style alphabet without ambiguous characters (no 0/O, 1/I/L).
_REF_ALPHABET = "23456789ABCDEFGHJKMNPQRSTVWXYZ"
_SPAM_MESSAGE = "We couldn't process this submission. Please try again or contact us on WhatsApp."


@dataclass(frozen=True)
class SubmissionResult:
    reference: str
    created: bool  # False when an existing booking was returned (idempotent replay/duplicate)


def new_reference() -> str:
    return "LUM-" + "".join(secrets.choice(_REF_ALPHABET) for _ in range(6))


class BookingService:
    def __init__(self, session: AsyncSession, settings: Settings) -> None:
        self.session = session
        self.settings = settings
        self.leads = LeadRepository(session)
        self.bookings = BookingRepository(session)
        self.packages = PackageRepository(session)

    def _check_spam(self, payload: BookingCreate) -> None:
        if payload.website:
            log.info("booking_rejected", reason="honeypot")
            raise AppError(_SPAM_MESSAGE)
        if payload.form_started_at is not None:
            elapsed = time.time() - payload.form_started_at / 1000
            if elapsed < self.settings.booking_min_fill_seconds:
                log.info("booking_rejected", reason="too_fast")
                raise AppError(_SPAM_MESSAGE)

    async def _check_rate_limits(self, email: str, ip_hash: bytes, now: datetime) -> None:
        since = now - timedelta(hours=1)
        if await self.bookings.count_since_by_ip(ip_hash, since) >= (
            self.settings.booking_limit_per_ip_hour
        ):
            raise RateLimitedError(
                "Too many requests. Please try again later.", retry_after_seconds=3600
            )
        if await self.bookings.count_since_by_email(email, since) >= (
            self.settings.booking_limit_per_email_hour
        ):
            oldest = await self.bookings.oldest_since_by_email(email, since)
            retry = (
                3600 if oldest is None else int((oldest + timedelta(hours=1) - now).total_seconds())
            )
            raise RateLimitedError(
                "You've already sent several requests. Our team will be in touch.",
                retry_after_seconds=max(retry, 60),
            )

    async def submit(
        self, payload: BookingCreate, *, ip_hash: bytes, idempotency_key: str | None
    ) -> SubmissionResult:
        self._check_spam(payload)
        now = datetime.now(UTC)
        email = normalize_email(str(payload.email))

        async with self.session.begin():
            package_id = None
            if payload.package_code:
                package = await self.packages.get_active_by_code(payload.package_code)
                if package is None:
                    raise ValidationAppError(
                        "Some fields are invalid.",
                        details=[{"field": "package_code", "message": "Unknown package."}],
                    )
                package_id = package.id

            await self.leads.lock_identity(email)
            lead = await self.leads.find_for_update(email, payload.phone)
            is_new_lead = lead is None

            if lead is not None:
                if idempotency_key:
                    replay = await self.bookings.by_idempotency_key(lead.id, idempotency_key)
                    if replay is not None:
                        return SubmissionResult(replay.reference, created=False)
                duplicate = await self.bookings.recent_duplicate(
                    lead.id,
                    package_id,
                    payload.fitness_goal,
                    now - timedelta(minutes=self.settings.booking_duplicate_window_minutes),
                )
                if duplicate is not None:
                    return SubmissionResult(duplicate.reference, created=False)

            await self._check_rate_limits(email, ip_hash, now)

            if lead is None:
                lead = Lead(
                    full_name=payload.full_name,
                    email=str(payload.email),
                    email_normalized=email,
                    phone_e164=payload.phone,
                    country=payload.country,
                    emirate=payload.emirate,
                    area=payload.area,
                    status=LeadStatus.NEW,
                    first_source=payload.attribution.utm_source or "website",
                    first_utm=payload.attribution.utm(),
                    first_referrer=payload.attribution.referrer,
                    first_landing_page=payload.attribution.landing_page,
                    status_changed_at=now,
                )
                self.session.add(lead)
                await self.session.flush()
                record(
                    self.session,
                    "lead.created",
                    "lead",
                    lead.id,
                    ip_hash=ip_hash,
                    metadata={"source": lead.first_source},
                )
            elif lead.status in AUTO_BOOKING_REQUESTED_FROM:
                previous = lead.status
                lead.status = LeadStatus.BOOKING_REQUESTED
                lead.status_changed_at = now
                record(
                    self.session,
                    "lead.status_changed",
                    "lead",
                    lead.id,
                    ip_hash=ip_hash,
                    metadata={
                        "from": previous.value,
                        "to": lead.status.value,
                        "reason": "booking_submitted",
                    },
                )

            reference = new_reference()
            while await self.bookings.reference_exists(reference):
                reference = new_reference()

            booking = Booking(
                reference=reference,
                lead_id=lead.id,
                package_id=package_id,
                fitness_goal=payload.fitness_goal,
                preferred_schedule=payload.preferred_schedule.model_dump(),
                training_location_type=payload.location_type,
                emirate=payload.emirate,
                area=payload.area,
                notes=payload.notes,
                status="submitted",
                utm=payload.attribution.utm(),
                referrer=payload.attribution.referrer,
                landing_page=payload.attribution.landing_page,
                idempotency_key=idempotency_key,
                ip_hash=ip_hash,
            )
            self.session.add(booking)
            await self.session.flush()
            record(
                self.session,
                "booking.created",
                "booking",
                booking.id,
                ip_hash=ip_hash,
                metadata={
                    "lead_id": str(lead.id),
                    "reference": reference,
                    "package": payload.package_code,
                },
            )

            await self._record_consents(lead, payload, ip_hash, record_all=is_new_lead)

        return SubmissionResult(reference, created=True)

    async def _record_consents(
        self, lead: Lead, payload: BookingCreate, ip_hash: bytes, *, record_all: bool
    ) -> None:
        current = {} if record_all else await self.leads.current_consents(lead.id)
        for channel, granted in payload.marketing_consent.model_dump().items():
            if record_all or current.get(channel) != granted:
                self.session.add(
                    MarketingConsent(
                        lead_id=lead.id,
                        channel=channel,
                        granted=granted,
                        consent_text_version=self.settings.consent_text_version,
                        source="booking_form",
                        ip_hash=ip_hash,
                    )
                )
