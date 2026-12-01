import uuid
from datetime import datetime

from sqlalchemy import func, select, update
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.auth.models import OtpCode
from app.modules.leads.models import Lead
from app.modules.users.models import Role, User, UserSession


class AuthRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    # ---- OTP ---------------------------------------------------------------
    async def latest_code_time(self, email: str) -> datetime | None:
        return await self.session.scalar(
            select(func.max(OtpCode.created_at)).where(OtpCode.email_normalized == email)
        )

    async def count_codes_since(
        self, *, since: datetime, email: str | None = None, ip_hash: bytes | None = None
    ) -> int:
        query = select(func.count()).select_from(OtpCode).where(OtpCode.created_at >= since)
        if email is not None:
            query = query.where(OtpCode.email_normalized == email)
        if ip_hash is not None:
            query = query.where(OtpCode.ip_hash == ip_hash)
        return int(await self.session.scalar(query) or 0)

    async def expire_open_codes(self, email: str, purpose: str, now: datetime) -> None:
        await self.session.execute(
            update(OtpCode)
            .where(
                OtpCode.email_normalized == email,
                OtpCode.purpose == purpose,
                OtpCode.consumed_at.is_(None),
                OtpCode.expires_at > now,
            )
            .values(expires_at=now)
        )

    async def active_code_for_update(
        self, email: str, purpose: str, now: datetime
    ) -> OtpCode | None:
        return await self.session.scalar(
            select(OtpCode)
            .where(
                OtpCode.email_normalized == email,
                OtpCode.purpose == purpose,
                OtpCode.consumed_at.is_(None),
                OtpCode.expires_at > now,
            )
            .order_by(OtpCode.created_at.desc())
            .limit(1)
            .with_for_update()
        )

    # ---- Users & sessions ----------------------------------------------------
    async def user_by_email(self, email: str) -> User | None:
        return await self.session.scalar(select(User).where(User.email_normalized == email))

    async def role(self, name: str) -> Role:
        role = await self.session.scalar(select(Role).where(Role.name == name))
        if role is None:  # seeded by migration 0002
            raise RuntimeError(f"Role {name!r} missing; run migrations.")
        return role

    async def link_leads_to_user(self, email: str, user_id: uuid.UUID) -> None:
        await self.session.execute(
            update(Lead)
            .where(Lead.email_normalized == email, Lead.user_id.is_(None))
            .values(user_id=user_id)
        )

    async def session_by_token_hash(self, token_hash: bytes, now: datetime) -> UserSession | None:
        return await self.session.scalar(
            select(UserSession).where(
                UserSession.token_hash == token_hash,
                UserSession.revoked_at.is_(None),
                UserSession.expires_at > now,
            )
        )

    async def user_by_id(self, user_id: uuid.UUID) -> User | None:
        return await self.session.get(User, user_id)
