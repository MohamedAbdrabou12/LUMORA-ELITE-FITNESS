"""Passwordless email OTP and server-side sessions (FR-AUTH, ADR-005)."""

import hashlib
import hmac
import secrets
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta

import structlog
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import Settings
from app.core.errors import AppError, RateLimitedError, ServiceUnavailableError
from app.core.security import keyed_hash, normalize_email
from app.db.session import transaction
from app.modules.audit.service import record
from app.modules.auth.models import OtpCode
from app.modules.auth.repository import AuthRepository
from app.modules.auth.schemas import OtpRequest, OtpVerify
from app.modules.notifications.email import EmailBackend, EmailDeliveryError
from app.modules.notifications.templates import otp_email
from app.modules.users.models import User, UserSession

log = structlog.get_logger(__name__)

STAFF_ROLES = frozenset({"admin", "trainer"})
_INVALID_CODE = "The code is invalid or has expired. Request a new code and try again."


class InvalidCodeError(AppError):
    code = "INVALID_CODE"


@dataclass(frozen=True)
class IssuedSession:
    user: User
    token: str
    csrf_token: str
    expires_at: datetime


def token_hash(token: str) -> bytes:
    return hashlib.sha256(token.encode()).digest()


def _code_hash(email: str, purpose: str, code: str) -> bytes:
    # Bound to email + purpose so a hash can't be replayed for another account or flow.
    return keyed_hash(f"{email}:{purpose}:{code}", purpose="otp")


class AuthService:
    def __init__(self, session: AsyncSession, settings: Settings, email: EmailBackend) -> None:
        self.session = session
        self.settings = settings
        self.email = email
        self.repo = AuthRepository(session)

    # ---- request ---------------------------------------------------------------
    async def request_code(self, payload: OtpRequest, *, ip_hash: bytes) -> None:
        """Always returns normally for unknown emails (no account enumeration)."""
        email = normalize_email(str(payload.email))
        now = datetime.now(UTC)
        s = self.settings
        code: str | None = None

        async with transaction(self.session):
            await self._check_limits(email, ip_hash, now)
            user = await self.repo.user_by_email(email)
            # Signup for an existing account silently becomes a login code.
            purpose = "login" if user is not None else payload.purpose
            should_send = user is not None or payload.purpose == "signup"
            if user is not None and not user.is_active:
                should_send = False
            # A row is stored even when nothing is sent, so limits apply identically.
            await self.repo.expire_open_codes(email, purpose, now)
            code = f"{secrets.randbelow(10**6):06d}"
            self.session.add(
                OtpCode(
                    email_normalized=email,
                    purpose=purpose,
                    code_hash=_code_hash(email, purpose, code),
                    expires_at=now + timedelta(seconds=s.otp_ttl_seconds)
                    if should_send
                    else now,  # unusable placeholder
                    ip_hash=ip_hash,
                )
            )
            if not should_send:
                code = None

        if code is not None:
            try:
                await self.email.send(otp_email(str(payload.email), code, s.otp_ttl_seconds // 60))
            except EmailDeliveryError as exc:
                raise ServiceUnavailableError(
                    "We couldn't send the code right now. Please try again shortly."
                ) from exc

    async def _check_limits(self, email: str, ip_hash: bytes, now: datetime) -> None:
        s = self.settings
        last = await self.repo.latest_code_time(email)
        if last is not None and (now - last).total_seconds() < s.otp_resend_cooldown_seconds:
            wait = s.otp_resend_cooldown_seconds - int((now - last).total_seconds())
            raise RateLimitedError(
                f"Please wait {wait} seconds before requesting another code.",
                retry_after_seconds=max(wait, 1),
            )
        if (
            await self.repo.count_codes_since(email=email, since=now - timedelta(minutes=15))
            >= s.otp_limit_per_email_15min
        ):
            raise RateLimitedError(
                "Too many codes requested. Please try again in 15 minutes.",
                retry_after_seconds=900,
            )
        if (
            await self.repo.count_codes_since(ip_hash=ip_hash, since=now - timedelta(hours=1))
            >= s.otp_limit_per_ip_hour
        ):
            raise RateLimitedError(
                "Too many requests. Please try again later.", retry_after_seconds=3600
            )

    # ---- verify ----------------------------------------------------------------
    async def verify_code(
        self, payload: OtpVerify, *, ip_hash: bytes, user_agent: str | None
    ) -> IssuedSession:
        email = normalize_email(str(payload.email))
        now = datetime.now(UTC)

        async with transaction(self.session):
            user = await self.repo.user_by_email(email)
            purpose = "login" if user is not None else payload.purpose
            otp = await self.repo.active_code_for_update(email, purpose, now)
            if otp is None or otp.attempts >= self.settings.otp_max_attempts:
                raise InvalidCodeError(_INVALID_CODE)

            otp.attempts += 1
            matches = hmac.compare_digest(otp.code_hash, _code_hash(email, purpose, payload.code))
            if not matches:
                record(
                    self.session,
                    "auth.otp_failed",
                    "user",
                    user.id if user else None,
                    ip_hash=ip_hash,
                    metadata={"attempt": otp.attempts},
                )
                # Commit the attempt counter, then report failure.
                await self.session.flush()
                failed = True
            else:
                failed = False
                otp.consumed_at = now

            if not failed:
                if user is None:
                    if not payload.full_name or not payload.phone:
                        # Raising rolls back, so the code stays usable for a resubmission.
                        raise AppError(
                            "Enter your full name and phone number to create your account.",
                            details=[
                                {"field": "full_name", "message": "Required to sign up."},
                                {"field": "phone", "message": "Required to sign up."},
                            ],
                        )
                    user = User(
                        full_name=payload.full_name,
                        email=str(payload.email),
                        email_normalized=email,
                        phone_e164=payload.phone,
                        roles=[await self.repo.role("customer")],
                    )
                    self.session.add(user)
                    await self.session.flush()
                    await self.repo.link_leads_to_user(email, user.id)
                    record(
                        self.session,
                        "user.created",
                        "user",
                        user.id,
                        actor_user_id=user.id,
                        ip_hash=ip_hash,
                        metadata={"via": "otp_signup"},
                    )
                if not user.is_active:
                    raise InvalidCodeError(_INVALID_CODE)
                user.email_verified_at = user.email_verified_at or now
                user.last_login_at = now
                issued = self._new_session(user, now, ip_hash, user_agent)
                record(
                    self.session,
                    "auth.login",
                    "user",
                    user.id,
                    actor_user_id=user.id,
                    ip_hash=ip_hash,
                )

        if failed:
            raise InvalidCodeError(_INVALID_CODE)
        return issued

    def _new_session(
        self, user: User, now: datetime, ip_hash: bytes, user_agent: str | None
    ) -> IssuedSession:
        is_staff = any(r.name in STAFF_ROLES for r in user.roles)
        hours = (
            self.settings.session_ttl_staff_hours
            if is_staff
            else self.settings.session_ttl_customer_hours
        )
        token, csrf = secrets.token_urlsafe(32), secrets.token_urlsafe(32)
        expires = now + timedelta(hours=hours)
        self.session.add(
            UserSession(
                user_id=user.id,
                token_hash=token_hash(token),
                csrf_token_hash=token_hash(csrf),
                expires_at=expires,
                ip_hash=ip_hash,
                user_agent=(user_agent or "")[:256] or None,
            )
        )
        return IssuedSession(user=user, token=token, csrf_token=csrf, expires_at=expires)

    # ---- logout ------------------------------------------------------------------
    async def revoke(self, user_session: UserSession, *, ip_hash: bytes) -> None:
        async with transaction(self.session):
            merged = await self.session.merge(user_session)
            merged.revoked_at = datetime.now(UTC)
            record(
                self.session,
                "auth.logout",
                "user",
                merged.user_id,
                actor_user_id=merged.user_id,
                ip_hash=ip_hash,
            )
