"""Staff lead management. Every mutation is scoped, validated and audited."""

import uuid
from datetime import UTC, datetime, timedelta
from typing import Any

from fastapi import status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.errors import AppError, ConflictError, NotFoundError, ValidationAppError
from app.db.session import transaction
from app.modules.admin.export import EXPORT_ROW_LIMIT, current_consents, render_csv
from app.modules.admin.repository import AdminRepository, StaffScope
from app.modules.admin.schemas import (
    ActivityView,
    AnalyticsFilters,
    AssignmentUpdate,
    BookingAdminView,
    ConsentView,
    LeadDetail,
    LeadFilters,
    LeadStatusUpdate,
    LeadSummary,
    NoteCreate,
    NoteView,
    Overview,
    PackageStats,
    Page,
    RecentCounts,
    SegmentStats,
    SourceAnalytics,
    TrainerRef,
)
from app.modules.audit.service import record
from app.modules.leads.domain import (
    EMIRATES,
    InvalidTransitionError,
    LeadStatus,
    allowed_transitions,
    ensure_transition,
)
from app.modules.leads.models import AdminNote, Lead
from app.modules.trainers.models import Trainer

_NOT_FOUND = "Lead not found."
UNKNOWN_EMIRATE = "unknown"


class ForbiddenActionError(AppError):
    status_code = status.HTTP_403_FORBIDDEN
    code = "FORBIDDEN"


def _summary(lead: Lead, trainer: Trainer | None, count: int, package: str | None) -> LeadSummary:
    return LeadSummary(
        id=lead.id,
        full_name=lead.full_name,
        email=lead.email,
        phone=lead.phone_e164,
        emirate=lead.emirate,
        area=lead.area,
        status=lead.status,
        first_source=lead.first_source,
        assigned_trainer=TrainerRef(id=trainer.id, display_name=trainer.display_name)
        if trainer
        else None,
        latest_package=package,
        bookings_count=count,
        created_at=lead.created_at,
        status_changed_at=lead.status_changed_at,
    )


class AdminService:
    def __init__(self, session: AsyncSession, scope: StaffScope, actor_id: uuid.UUID) -> None:
        self.session = session
        self.scope = scope
        self.actor_id = actor_id
        self.repo = AdminRepository(session)

    async def list_leads(self, filters: LeadFilters) -> Page[LeadSummary]:
        rows, total = await self.repo.list_leads(self.scope, filters)
        return Page(
            items=[_summary(lead, trainer, count, pkg) for lead, trainer, count, pkg in rows],
            page=filters.page,
            page_size=filters.page_size,
            total=total,
        )

    async def _scoped_lead(self, lead_id: uuid.UUID, *, lock: bool = False) -> Lead:
        lead = await self.repo.get_lead(self.scope, lead_id, lock=lock)
        if lead is None:  # out-of-scope leads are indistinguishable from missing ones
            raise NotFoundError(_NOT_FOUND)
        return lead

    async def detail(self, lead_id: uuid.UUID) -> LeadDetail:
        lead = await self._scoped_lead(lead_id)
        trainer = (
            await self.repo.trainer(lead.assigned_trainer_id) if lead.assigned_trainer_id else None
        )
        bookings = await self.repo.bookings(lead.id)
        consents = await self.repo.consents(lead.id)
        current: dict[str, bool] = {}
        for c in consents:  # newest first
            current.setdefault(c.channel, c.granted)
        summary = _summary(lead, trainer, len(bookings), bookings[0][1] if bookings else None)
        return LeadDetail(
            **summary.model_dump(),
            country=lead.country,
            first_utm=lead.first_utm,
            first_referrer=lead.first_referrer,
            first_landing_page=lead.first_landing_page,
            lost_reason=lead.lost_reason,
            converted_package=await self.repo.package_code(lead.converted_package_id),
            current_consents=current,
            consent_history=[
                ConsentView(
                    channel=c.channel,
                    granted=c.granted,
                    source=c.source,
                    consent_text_version=c.consent_text_version,
                    created_at=c.created_at,
                )
                for c in consents
            ],
            bookings=[
                BookingAdminView(
                    id=b.id,
                    reference=b.reference,
                    status=b.status,
                    package=code,
                    fitness_goal=b.fitness_goal,
                    training_location_type=b.training_location_type,
                    preferred_schedule=b.preferred_schedule,
                    notes=b.notes,
                    utm=b.utm,
                    landing_page=b.landing_page,
                    created_at=b.created_at,
                )
                for b, code in bookings
            ],
            notes=[
                NoteView(id=n.id, body=n.body, author_name=author, created_at=n.created_at)
                for n, author in await self.repo.notes(lead.id)
            ],
            activity=[
                ActivityView(
                    action=a.action, actor_name=actor, metadata=a.metadata_, created_at=a.created_at
                )
                for a, actor in await self.repo.activity(lead.id)
            ],
            allowed_transitions=sorted(
                allowed_transitions(lead.status, is_admin=self.scope.is_admin)
            ),
        )

    async def update_status(
        self, lead_id: uuid.UUID, change: LeadStatusUpdate, ip_hash: bytes
    ) -> LeadDetail:
        async with transaction(self.session):
            lead = await self._scoped_lead(lead_id, lock=True)
            previous = lead.status
            try:
                ensure_transition(previous, change.status, is_admin=self.scope.is_admin)
            except InvalidTransitionError as exc:
                raise ConflictError(str(exc)) from exc
            metadata: dict[str, Any] = {"from": previous.value, "to": change.status.value}
            if change.status is LeadStatus.CONVERTED:
                package_id = (
                    await self.repo.package_id(change.converted_package)
                    if change.converted_package
                    else None
                )
                if package_id is None:
                    raise ValidationAppError(
                        "Some fields are invalid.",
                        details=[{"field": "converted_package", "message": "Unknown package."}],
                    )
                lead.converted_package_id = package_id
                metadata["package"] = change.converted_package
            if change.status is LeadStatus.LOST:
                lead.lost_reason = change.lost_reason
                metadata["reason"] = change.lost_reason
            lead.status = change.status
            lead.status_changed_at = datetime.now(UTC)
            record(
                self.session,
                "lead.status_changed",
                "lead",
                lead.id,
                actor_user_id=self.actor_id,
                ip_hash=ip_hash,
                metadata=metadata,
            )
        return await self.detail(lead_id)

    async def assign(
        self, lead_id: uuid.UUID, change: AssignmentUpdate, ip_hash: bytes
    ) -> LeadDetail:
        if not self.scope.is_admin:
            raise ForbiddenActionError("Only administrators can assign leads.")
        async with transaction(self.session):
            lead = await self._scoped_lead(lead_id, lock=True)
            if change.trainer_id is not None and await self.repo.trainer(change.trainer_id) is None:
                raise ValidationAppError(
                    "Some fields are invalid.",
                    details=[{"field": "trainer_id", "message": "Unknown trainer."}],
                )
            previous = lead.assigned_trainer_id
            lead.assigned_trainer_id = change.trainer_id
            record(
                self.session,
                "lead.assigned",
                "lead",
                lead.id,
                actor_user_id=self.actor_id,
                ip_hash=ip_hash,
                metadata={
                    "from": str(previous) if previous else None,
                    "to": str(change.trainer_id) if change.trainer_id else None,
                },
            )
        return await self.detail(lead_id)

    async def add_note(self, lead_id: uuid.UUID, note: NoteCreate, ip_hash: bytes) -> NoteView:
        async with transaction(self.session):
            lead = await self._scoped_lead(lead_id)
            entity = AdminNote(lead_id=lead.id, author_id=self.actor_id, body=note.body)
            self.session.add(entity)
            await self.session.flush()
            # The note text itself stays out of the audit log.
            record(
                self.session,
                "lead.note_added",
                "lead",
                lead.id,
                actor_user_id=self.actor_id,
                ip_hash=ip_hash,
                metadata={"note_id": str(entity.id)},
            )
        return NoteView(
            id=entity.id, body=entity.body, author_name=None, created_at=entity.created_at
        )

    async def trainers(self) -> list[TrainerRef]:
        if not self.scope.is_admin:
            raise ForbiddenActionError("Only administrators can view the trainer list.")
        return [
            TrainerRef(id=t.id, display_name=t.display_name) for t in await self.repo.trainers()
        ]

    async def export_csv(self, filters: LeadFilters, ip_hash: bytes) -> tuple[bytes, int]:
        """Admin-only CSV of the filtered leads. Audited without personal data."""
        if not self.scope.is_admin:
            raise ForbiddenActionError("Only administrators can export leads.")
        everything = filters.model_copy(update={"page": 1, "page_size": EXPORT_ROW_LIMIT + 1})
        rows, total = await self.repo.list_leads(self.scope, everything)
        if total > EXPORT_ROW_LIMIT:
            raise ValidationAppError(
                f"Too many leads to export ({total}). Narrow the filters to "
                f"{EXPORT_ROW_LIMIT} or fewer."
            )
        consents = await current_consents(self.session, [lead.id for lead, *_ in rows])

        def consent(lead_id: uuid.UUID, channel: str) -> str:
            value = consents.get((lead_id, channel))
            return "" if value is None else ("yes" if value else "no")

        body = render_csv(
            (
                lead.created_at.isoformat(timespec="seconds"),
                lead.full_name,
                lead.email,
                lead.phone_e164,
                lead.emirate,
                lead.area,
                lead.status.value,
                lead.first_source,
                (lead.first_utm or {}).get("campaign"),
                package,
                count,
                trainer.display_name if trainer else None,
                consent(lead.id, "email"),
                consent(lead.id, "whatsapp"),
                consent(lead.id, "phone"),
            )
            for lead, trainer, count, package in rows
        )
        async with transaction(self.session):
            record(
                self.session,
                "lead.exported",
                "lead",
                None,
                actor_user_id=self.actor_id,
                ip_hash=ip_hash,
                metadata={
                    "rows": total,
                    "filters": filters.model_dump(mode="json", exclude_defaults=True),
                },
            )
        return body, total

    # --- Analytics. Read-only; a trainer gets the same aggregates over assigned leads only. ---

    async def overview(self, filters: AnalyticsFilters) -> Overview:
        now = datetime.now(UTC)
        since_7, since_30 = now - timedelta(days=7), now - timedelta(days=30)
        leads, leads_7, leads_30 = await self.repo.lead_totals(
            self.scope, filters, since_7, since_30
        )
        bookings, bookings_7, bookings_30 = await self.repo.booking_totals(
            self.scope, filters, since_7, since_30
        )
        by_status = dict.fromkeys(LeadStatus, 0)
        for lead_status, count in await self.repo.leads_by_status(self.scope, filters):
            by_status[lead_status] = count
        return Overview(
            total_leads=leads,
            total_bookings=bookings,
            leads_by_status=by_status,
            new_leads=RecentCounts(last_7_days=leads_7, last_30_days=leads_30),
            new_bookings=RecentCounts(last_7_days=bookings_7, last_30_days=bookings_30),
        )

    async def package_analytics(self, filters: AnalyticsFilters) -> list[PackageStats]:
        bookings = dict(await self.repo.bookings_by_package(self.scope, filters))
        converted = dict(await self.repo.conversions_by_package(self.scope, filters))
        return [
            PackageStats(
                package=code, bookings=bookings.get(code, 0), converted_leads=converted.get(code, 0)
            )
            for code in await self.repo.package_codes()
        ]

    async def source_analytics(self, filters: AnalyticsFilters) -> SourceAnalytics:
        by_source = await self.repo.leads_by_source(self.scope, filters)
        by_campaign = await self.repo.leads_by_campaign(self.scope, filters)
        return SourceAnalytics(
            by_source=[SegmentStats(key=k, leads=n, converted=c) for k, n, c in by_source],
            by_campaign=[SegmentStats(key=k, leads=n, converted=c) for k, n, c in by_campaign],
        )

    async def emirate_analytics(self, filters: AnalyticsFilters) -> list[SegmentStats]:
        """Every emirate plus "unknown" (no emirate given), zero-filled, in a stable order."""
        rows = await self.repo.leads_by_emirate(self.scope, filters, UNKNOWN_EMIRATE)
        found = {key: SegmentStats(key=key, leads=n, converted=c) for key, n, c in rows}
        return [
            found.get(key) or SegmentStats(key=key, leads=0, converted=0)
            for key in (*EMIRATES, UNKNOWN_EMIRATE)
        ]
