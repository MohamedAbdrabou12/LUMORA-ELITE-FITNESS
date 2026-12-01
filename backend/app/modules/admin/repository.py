"""Staff lead queries. Trainer scoping is applied here, in SQL, for every read and write."""

import uuid
from collections.abc import Sequence
from datetime import datetime
from typing import Any

from sqlalchemy import (
    ColumnElement,
    Label,
    Select,
    SQLColumnExpression,
    and_,
    func,
    or_,
    select,
    true,
)
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import aliased

from app.modules.admin.schemas import AnalyticsFilters, LeadFilters
from app.modules.audit.models import ActivityLog
from app.modules.bookings.models import Booking
from app.modules.leads.domain import LeadStatus
from app.modules.leads.models import AdminNote, Lead, MarketingConsent
from app.modules.packages.models import Package
from app.modules.trainers.models import Trainer
from app.modules.users.models import User


def _escape_like(value: str) -> str:
    return value.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")


class StaffScope:
    """None = admin (all leads); otherwise the trainer id whose assigned leads are visible."""

    def __init__(self, trainer_id: uuid.UUID | None, *, is_admin: bool) -> None:
        self.trainer_id = trainer_id
        self.is_admin = is_admin

    def condition(self) -> ColumnElement[bool]:
        if self.is_admin:
            return true()
        if self.trainer_id is None:  # trainer account without a trainer profile sees nothing
            return Lead.id.is_(None)
        return Lead.assigned_trainer_id == self.trainer_id


def _window(column: Any, f: AnalyticsFilters) -> list[ColumnElement[bool]]:
    conditions: list[ColumnElement[bool]] = []
    if f.created_from is not None:
        conditions.append(column >= f.created_from)
    if f.created_to is not None:
        conditions.append(column < f.created_to)
    return conditions


class AdminRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def trainer_id_for_user(self, user_id: uuid.UUID) -> uuid.UUID | None:
        return await self.session.scalar(select(Trainer.id).where(Trainer.user_id == user_id))

    def _filtered(self, scope: StaffScope, f: LeadFilters) -> Select[Lead]:
        query = select(Lead).where(scope.condition())
        if f.q:
            pattern = f"%{_escape_like(f.q.lower())}%"
            query = query.where(
                or_(
                    func.lower(Lead.full_name).like(pattern, escape="\\"),
                    Lead.email_normalized.like(pattern, escape="\\"),
                    Lead.phone_e164.like(f"%{_escape_like(f.q)}%", escape="\\"),
                )
            )
        if f.status is not None:
            query = query.where(Lead.status == f.status)
        if f.emirate is not None:
            query = query.where(Lead.emirate == f.emirate)
        if f.source is not None:
            query = query.where(Lead.first_source == f.source)
        if f.created_from is not None:
            query = query.where(Lead.created_at >= f.created_from)
        if f.created_to is not None:
            query = query.where(Lead.created_at < f.created_to)
        if f.assigned_trainer_id is not None:
            query = query.where(Lead.assigned_trainer_id == f.assigned_trainer_id)
        if f.package is not None:
            query = query.where(
                select(Booking.id)
                .join(Package, Package.id == Booking.package_id)
                .where(Booking.lead_id == Lead.id, Package.code == f.package)
                .exists()
            )
        return query

    async def list_leads(self, scope: StaffScope, f: LeadFilters) -> tuple[Sequence[Any], int]:
        base = self._filtered(scope, f).subquery()
        total = int(await self.session.scalar(select(func.count()).select_from(base)) or 0)

        lead = aliased(Lead, base)
        bookings_count = (
            select(func.count(Booking.id)).where(Booking.lead_id == lead.id).scalar_subquery()
        )
        latest_package = (
            select(Package.code)
            .join(Booking, Booking.package_id == Package.id)
            .where(Booking.lead_id == lead.id)
            .order_by(Booking.created_at.desc())
            .limit(1)
            .scalar_subquery()
        )
        column = getattr(lead, f.sort.lstrip("-"))
        order = column.desc().nulls_last() if f.sort.startswith("-") else column.asc()
        rows = await self.session.execute(
            select(lead, Trainer, bookings_count, latest_package)
            .outerjoin(Trainer, Trainer.id == lead.assigned_trainer_id)
            .order_by(order, lead.id)
            .offset((f.page - 1) * f.page_size)
            .limit(f.page_size)
        )
        return rows.all(), total

    async def get_lead(
        self, scope: StaffScope, lead_id: uuid.UUID, *, lock: bool = False
    ) -> Lead | None:
        query = select(Lead).where(Lead.id == lead_id, scope.condition())
        if lock:
            query = query.with_for_update()
        return await self.session.scalar(query)

    async def trainer(self, trainer_id: uuid.UUID) -> Trainer | None:
        return await self.session.get(Trainer, trainer_id)

    async def package_id(self, code: str) -> uuid.UUID | None:
        return await self.session.scalar(select(Package.id).where(Package.code == code))

    async def package_code(self, package_id: uuid.UUID | None) -> str | None:
        if package_id is None:
            return None
        return await self.session.scalar(select(Package.code).where(Package.id == package_id))

    async def bookings(self, lead_id: uuid.UUID) -> Sequence[Any]:
        rows = await self.session.execute(
            select(Booking, Package.code)
            .outerjoin(Package, Package.id == Booking.package_id)
            .where(Booking.lead_id == lead_id)
            .order_by(Booking.created_at.desc())
        )
        return rows.all()

    async def consents(self, lead_id: uuid.UUID) -> Sequence[MarketingConsent]:
        rows = await self.session.scalars(
            select(MarketingConsent)
            .where(MarketingConsent.lead_id == lead_id)
            .order_by(MarketingConsent.created_at.desc())
        )
        return rows.all()

    async def notes(self, lead_id: uuid.UUID) -> Sequence[Any]:
        rows = await self.session.execute(
            select(AdminNote, User.full_name)
            .outerjoin(User, User.id == AdminNote.author_id)
            .where(AdminNote.lead_id == lead_id)
            .order_by(AdminNote.created_at.desc())
        )
        return rows.all()

    async def activity(self, lead_id: uuid.UUID) -> Sequence[Any]:
        booking_ids = select(Booking.id).where(Booking.lead_id == lead_id)
        rows = await self.session.execute(
            select(ActivityLog, User.full_name)
            .outerjoin(User, User.id == ActivityLog.actor_user_id)
            .where(
                or_(
                    and_(ActivityLog.entity_type == "lead", ActivityLog.entity_id == lead_id),
                    and_(
                        ActivityLog.entity_type == "booking",
                        ActivityLog.entity_id.in_(booking_ids),
                    ),
                )
            )
            .order_by(ActivityLog.created_at.desc(), ActivityLog.id.desc())
            .limit(200)
        )
        return rows.all()

    async def trainers(self) -> Sequence[Trainer]:
        rows = await self.session.scalars(select(Trainer).order_by(Trainer.display_name))
        return rows.all()

    # --- Analytics: read-only aggregates, grouped in SQL and scoped like every lead read. ---

    async def lead_totals(
        self, scope: StaffScope, f: AnalyticsFilters, since_7: datetime, since_30: datetime
    ) -> tuple[int, int, int]:
        rows = await self.session.execute(
            select(
                func.count(),
                func.count().filter(Lead.created_at >= since_7),
                func.count().filter(Lead.created_at >= since_30),
            )
            .select_from(Lead)
            .where(scope.condition(), *_window(Lead.created_at, f))
        )
        total, recent_7, recent_30 = rows.one()
        return total, recent_7, recent_30

    async def booking_totals(
        self, scope: StaffScope, f: AnalyticsFilters, since_7: datetime, since_30: datetime
    ) -> tuple[int, int, int]:
        rows = await self.session.execute(
            select(
                func.count(),
                func.count().filter(Booking.created_at >= since_7),
                func.count().filter(Booking.created_at >= since_30),
            )
            .select_from(Booking)
            .join(Lead, Lead.id == Booking.lead_id)
            .where(scope.condition(), *_window(Booking.created_at, f))
        )
        total, recent_7, recent_30 = rows.one()
        return total, recent_7, recent_30

    async def leads_by_status(self, scope: StaffScope, f: AnalyticsFilters) -> Sequence[Any]:
        rows = await self.session.execute(
            select(Lead.status, func.count())
            .where(scope.condition(), *_window(Lead.created_at, f))
            .group_by(Lead.status)
        )
        return rows.all()

    async def package_codes(self) -> Sequence[str]:
        rows = await self.session.scalars(
            select(Package.code).order_by(Package.display_order, Package.code)
        )
        return rows.all()

    async def bookings_by_package(self, scope: StaffScope, f: AnalyticsFilters) -> Sequence[Any]:
        rows = await self.session.execute(
            select(Package.code, func.count(Booking.id))
            .join(Booking, Booking.package_id == Package.id)
            .join(Lead, Lead.id == Booking.lead_id)
            .where(scope.condition(), *_window(Booking.created_at, f))
            .group_by(Package.code)
        )
        return rows.all()

    async def conversions_by_package(self, scope: StaffScope, f: AnalyticsFilters) -> Sequence[Any]:
        rows = await self.session.execute(
            select(Package.code, func.count(Lead.id))
            .join(Lead, Lead.converted_package_id == Package.id)
            .where(scope.condition(), *_window(Lead.created_at, f))
            .group_by(Package.code)
        )
        return rows.all()

    async def leads_by_source(self, scope: StaffScope, f: AnalyticsFilters) -> Sequence[Any]:
        return await self._leads_by(scope, f, Lead.first_source)

    async def leads_by_campaign(self, scope: StaffScope, f: AnalyticsFilters) -> Sequence[Any]:
        return await self._leads_by(scope, f, Lead.first_utm["campaign"].astext)

    async def leads_by_emirate(
        self, scope: StaffScope, f: AnalyticsFilters, unknown: str
    ) -> Sequence[Any]:
        return await self._leads_by(scope, f, func.coalesce(Lead.emirate, unknown))

    async def _leads_by(
        self, scope: StaffScope, f: AnalyticsFilters, key: SQLColumnExpression[Any]
    ) -> Sequence[Any]:
        """(key, leads, converted) per distinct `key`, largest segments first."""
        segment: Label[Any] = key.label("segment")
        leads = func.count().label("lead_count")
        rows = await self.session.execute(
            select(segment, leads, func.count().filter(Lead.status == LeadStatus.CONVERTED))
            .select_from(Lead)
            .where(scope.condition(), *_window(Lead.created_at, f))
            .group_by(segment)
            .order_by(leads.desc(), segment.asc().nulls_last())
        )
        return rows.all()
