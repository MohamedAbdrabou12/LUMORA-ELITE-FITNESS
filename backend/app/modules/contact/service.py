"""Contact form submission: one transaction for lead, message, consent and audit."""

import time
from datetime import UTC, datetime, timedelta

import structlog
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import Settings
from app.core.errors import AppError, RateLimitedError
from app.core.security import normalize_email
from app.modules.audit.service import record
from app.modules.contact.models import ContactMessage
from app.modules.contact.repository import ContactRepository
from app.modules.contact.schemas import ContactCreate
from app.modules.leads.domain import LeadStatus
from app.modules.leads.models import Lead, MarketingConsent
from app.modules.leads.repository import LeadRepository

log = structlog.get_logger(__name__)

_SPAM_MESSAGE = "We couldn't process this submission. Please try again or contact us on WhatsApp."
SOURCE = "contact_form"


class ContactService:
    def __init__(self, session: AsyncSession, settings: Settings) -> None:
        self.session = session
        self.settings = settings
        self.leads = LeadRepository(session)
        self.messages = ContactRepository(session)

    def _check_spam(self, payload: ContactCreate) -> None:
        if payload.website:
            log.info("contact_rejected", reason="honeypot")
            raise AppError(_SPAM_MESSAGE)
        if payload.form_started_at is not None:
            elapsed = time.time() - payload.form_started_at / 1000
            if elapsed < self.settings.booking_min_fill_seconds:
                log.info("contact_rejected", reason="too_fast")
                raise AppError(_SPAM_MESSAGE)

    async def _check_rate_limits(self, email: str, ip_hash: bytes, now: datetime) -> None:
        since = now - timedelta(hours=1)
        if await self.messages.count_since_by_ip(ip_hash, since) >= (
            self.settings.contact_limit_per_ip_hour
        ):
            raise RateLimitedError(
                "Too many messages. Please try again later.", retry_after_seconds=3600
            )
        if await self.messages.count_since_by_email(email, since) >= (
            self.settings.contact_limit_per_email_hour
        ):
            raise RateLimitedError(
                "You've already sent several messages. Our team will be in touch.",
                retry_after_seconds=3600,
            )

    async def submit(self, payload: ContactCreate, *, ip_hash: bytes) -> bool:
        """Store the message. Returns False when it duplicates a very recent message."""
        self._check_spam(payload)
        now = datetime.now(UTC)
        email = normalize_email(str(payload.email))

        async with self.session.begin():
            await self.leads.lock_identity(email)
            lead = await self.leads.find_for_update(email, payload.phone)
            is_new_lead = lead is None

            if lead is not None and await self.messages.same_message_since(
                lead.id,
                payload.message,
                now - timedelta(minutes=self.settings.booking_duplicate_window_minutes),
            ):
                return False

            await self._check_rate_limits(email, ip_hash, now)

            if lead is None:
                lead = Lead(
                    full_name=payload.full_name,
                    email=str(payload.email),
                    email_normalized=email,
                    phone_e164=payload.phone,
                    status=LeadStatus.NEW,
                    first_source=payload.attribution.utm_source or SOURCE,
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

            message = ContactMessage(lead_id=lead.id, message=payload.message, ip_hash=ip_hash)
            self.session.add(message)
            await self.session.flush()
            # Never copy the message body into the audit log.
            record(
                self.session,
                "contact.created",
                "contact_message",
                message.id,
                ip_hash=ip_hash,
                metadata={"lead_id": str(lead.id)},
            )

            current = {} if is_new_lead else await self.leads.current_consents(lead.id)
            for channel, granted in payload.marketing_consent.model_dump().items():
                if is_new_lead or current.get(channel) != granted:
                    self.session.add(
                        MarketingConsent(
                            lead_id=lead.id,
                            channel=channel,
                            granted=granted,
                            consent_text_version=self.settings.consent_text_version,
                            source=SOURCE,
                            ip_hash=ip_hash,
                        )
                    )
        return True
