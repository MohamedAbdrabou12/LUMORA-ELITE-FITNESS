"""/api/v1/admin: staff-only lead management and analytics (admin = all, trainer = assigned)."""

import uuid
from datetime import UTC, datetime
from typing import Annotated

from fastapi import APIRouter, Depends, Query, Request, Response
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.responses import Envelope, Meta, error_responses
from app.core.security import keyed_hash
from app.db.session import get_session
from app.modules.admin.repository import AdminRepository, StaffScope
from app.modules.admin.schemas import (
    AnalyticsFilters,
    AssignmentUpdate,
    LeadDetail,
    LeadFilters,
    LeadStatusUpdate,
    LeadSummary,
    NoteCreate,
    NoteView,
    Overview,
    PackageStats,
    Page,
    SegmentStats,
    SourceAnalytics,
    TrainerRef,
)
from app.modules.admin.service import AdminService
from app.modules.auth.dependencies import AuthContext, require_csrf, require_roles

router = APIRouter(prefix="/admin", tags=["admin"])

Staff = Annotated[AuthContext, Depends(require_roles("admin", "trainer"))]


async def _service(auth: AuthContext, session: AsyncSession) -> AdminService:
    is_admin = "admin" in auth.role_names
    trainer_id = (
        None if is_admin else await AdminRepository(session).trainer_id_for_user(auth.user.id)
    )
    return AdminService(session, StaffScope(trainer_id, is_admin=is_admin), auth.user.id)


async def staff_service(
    auth: Staff, session: Annotated[AsyncSession, Depends(get_session)]
) -> AdminService:
    return await _service(auth, session)


async def staff_service_csrf(
    auth: Staff,
    _csrf: Annotated[AuthContext, Depends(require_csrf)],
    session: Annotated[AsyncSession, Depends(get_session)],
) -> AdminService:
    return await _service(auth, session)


# Every admin route needs a session (401) with the admin or trainer role (403).
STAFF_ERRORS = (401, 403)

Read = Annotated[AdminService, Depends(staff_service)]
Write = Annotated[AdminService, Depends(staff_service_csrf)]


def _meta(request: Request, **extra: object) -> Meta:
    return Meta(request_id=getattr(request.state, "request_id", None), **extra)


def _ip(request: Request) -> bytes:
    return keyed_hash(request.client.host if request.client else "unknown", purpose="ip")


@router.get(
    "/leads",
    summary="List leads",
    description="Search, filter, sort and paginate leads. Admins see every lead; trainers only "
    "the leads assigned to them.",
    responses=error_responses(*STAFF_ERRORS, 422),
)
async def list_leads(
    request: Request, service: Read, filters: Annotated[LeadFilters, Query()]
) -> Envelope[Page[LeadSummary]]:
    return Envelope(data=await service.list_leads(filters), meta=_meta(request))


# Declared before /leads/{lead_id} so the literal path wins.
@router.get(
    "/leads/export.csv",
    response_class=Response,
    summary="Export leads as CSV",
    description="Admin only. CSV (UTF-8 with BOM) of the leads matching the list filters, "
    "capped at 5,000 rows, with spreadsheet formula injection neutralised. Every export is "
    "recorded in the activity log with its filters and row count.",
    responses={
        200: {"content": {"text/csv": {}}, "description": "The CSV file as an attachment."},
        **error_responses(*STAFF_ERRORS, 422),
    },
)
async def export_leads(
    request: Request, service: Read, filters: Annotated[LeadFilters, Query()]
) -> Response:
    body, rows = await service.export_csv(filters, _ip(request))
    stamp = datetime.now(UTC).strftime("%Y%m%d-%H%M")
    return Response(
        content=body,
        media_type="text/csv; charset=utf-8",
        headers={
            "Content-Disposition": f'attachment; filename="lumora-leads-{stamp}.csv"',
            "Cache-Control": "no-store",
            "X-Export-Rows": str(rows),
        },
    )


@router.get(
    "/leads/{lead_id}",
    summary="Get lead detail",
    description="Lead with its bookings, consent history, internal notes, activity and the "
    "status transitions the caller may apply. Leads outside a trainer's scope return 404.",
    responses=error_responses(*STAFF_ERRORS, 404, 422),
)
async def lead_detail(request: Request, service: Read, lead_id: uuid.UUID) -> Envelope[LeadDetail]:
    return Envelope(data=await service.detail(lead_id), meta=_meta(request))


@router.patch(
    "/leads/{lead_id}",
    summary="Change lead status",
    description="Apply a lifecycle transition (see docs/API_DESIGN.md). `LOST` needs a "
    "`lost_reason`; `CONVERTED` needs the purchased `converted_package`. Disallowed "
    "transitions return 409. Requires the `X-CSRF-Token` header. Audited.",
    responses=error_responses(*STAFF_ERRORS, 404, 409, 422),
)
async def update_status(
    request: Request, service: Write, lead_id: uuid.UUID, payload: LeadStatusUpdate
) -> Envelope[LeadDetail]:
    return Envelope(
        data=await service.update_status(lead_id, payload, _ip(request)), meta=_meta(request)
    )


@router.patch(
    "/leads/{lead_id}/assignment",
    summary="Assign a trainer",
    description="Admin only. Assign the lead to a trainer, or unassign it with `null`. "
    "Requires the `X-CSRF-Token` header. Audited.",
    responses=error_responses(*STAFF_ERRORS, 404, 422),
)
async def assign(
    request: Request, service: Write, lead_id: uuid.UUID, payload: AssignmentUpdate
) -> Envelope[LeadDetail]:
    return Envelope(data=await service.assign(lead_id, payload, _ip(request)), meta=_meta(request))


@router.post(
    "/leads/{lead_id}/notes",
    status_code=201,
    summary="Add an internal note",
    description="Staff-only note on the lead, never shown to customers. The note text is not "
    "copied into the activity log. Requires the `X-CSRF-Token` header.",
    responses=error_responses(*STAFF_ERRORS, 404, 422),
)
async def add_note(
    request: Request, service: Write, lead_id: uuid.UUID, payload: NoteCreate
) -> Envelope[NoteView]:
    return Envelope(
        data=await service.add_note(lead_id, payload, _ip(request)), meta=_meta(request)
    )


@router.get(
    "/trainers",
    summary="List trainers",
    description="Admin only. Trainers available for lead assignment.",
    responses=error_responses(*STAFF_ERRORS),
)
async def trainers(request: Request, service: Read) -> Envelope[list[TrainerRef]]:
    return Envelope(data=await service.trainers(), meta=_meta(request))


ANALYTICS_SCOPE = (
    " Optional `created_from` (inclusive) / `created_to` (exclusive) limit the window; naive "
    "datetimes are read as UTC. Admins see all leads; trainers only their assigned leads."
)


@router.get(
    "/overview",
    summary="Get dashboard KPIs",
    description="Lead counts per status (all six, zero-filled), total leads and booking "
    "requests, and new leads and bookings in the last 7 and 30 days." + ANALYTICS_SCOPE,
    responses=error_responses(*STAFF_ERRORS, 422),
)
async def overview(
    request: Request, service: Read, filters: Annotated[AnalyticsFilters, Query()]
) -> Envelope[Overview]:
    return Envelope(data=await service.overview(filters), meta=_meta(request))


@router.get(
    "/analytics/packages",
    summary="Get analytics by package",
    description="Per package code: booking requests and leads converted to that package."
    + ANALYTICS_SCOPE,
    responses=error_responses(*STAFF_ERRORS, 422),
)
async def package_analytics(
    request: Request, service: Read, filters: Annotated[AnalyticsFilters, Query()]
) -> Envelope[list[PackageStats]]:
    return Envelope(data=await service.package_analytics(filters), meta=_meta(request))


@router.get(
    "/analytics/sources",
    summary="Get analytics by source and campaign",
    description="Leads and conversions per first-touch source and per UTM campaign "
    "(`null` when none)." + ANALYTICS_SCOPE,
    responses=error_responses(*STAFF_ERRORS, 422),
)
async def source_analytics(
    request: Request, service: Read, filters: Annotated[AnalyticsFilters, Query()]
) -> Envelope[SourceAnalytics]:
    return Envelope(data=await service.source_analytics(filters), meta=_meta(request))


@router.get(
    "/analytics/emirates",
    summary="Get analytics by emirate",
    description="Leads and conversions per emirate, zero-filled, with `unknown` for leads "
    "without one." + ANALYTICS_SCOPE,
    responses=error_responses(*STAFF_ERRORS, 422),
)
async def emirate_analytics(
    request: Request, service: Read, filters: Annotated[AnalyticsFilters, Query()]
) -> Envelope[list[SegmentStats]]:
    return Envelope(data=await service.emirate_analytics(filters), meta=_meta(request))
