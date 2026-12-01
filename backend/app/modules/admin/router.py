"""/api/v1/admin: staff-only lead management and analytics (admin = all, trainer = assigned)."""

import uuid
from datetime import UTC, datetime
from typing import Annotated

from fastapi import APIRouter, Depends, Query, Request, Response
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.responses import Envelope, Meta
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


Read = Annotated[AdminService, Depends(staff_service)]
Write = Annotated[AdminService, Depends(staff_service_csrf)]


def _meta(request: Request, **extra: object) -> Meta:
    return Meta(request_id=getattr(request.state, "request_id", None), **extra)


def _ip(request: Request) -> bytes:
    return keyed_hash(request.client.host if request.client else "unknown", purpose="ip")


@router.get("/leads")
async def list_leads(
    request: Request, service: Read, filters: Annotated[LeadFilters, Query()]
) -> Envelope[Page[LeadSummary]]:
    return Envelope(data=await service.list_leads(filters), meta=_meta(request))


@router.get("/leads/export.csv", response_class=Response)
async def export_leads(
    request: Request, service: Read, filters: Annotated[LeadFilters, Query()]
) -> Response:
    """Declared before /leads/{lead_id} so the literal path wins."""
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


@router.get("/leads/{lead_id}")
async def lead_detail(request: Request, service: Read, lead_id: uuid.UUID) -> Envelope[LeadDetail]:
    return Envelope(data=await service.detail(lead_id), meta=_meta(request))


@router.patch("/leads/{lead_id}")
async def update_status(
    request: Request, service: Write, lead_id: uuid.UUID, payload: LeadStatusUpdate
) -> Envelope[LeadDetail]:
    return Envelope(
        data=await service.update_status(lead_id, payload, _ip(request)), meta=_meta(request)
    )


@router.patch("/leads/{lead_id}/assignment")
async def assign(
    request: Request, service: Write, lead_id: uuid.UUID, payload: AssignmentUpdate
) -> Envelope[LeadDetail]:
    return Envelope(data=await service.assign(lead_id, payload, _ip(request)), meta=_meta(request))


@router.post("/leads/{lead_id}/notes", status_code=201)
async def add_note(
    request: Request, service: Write, lead_id: uuid.UUID, payload: NoteCreate
) -> Envelope[NoteView]:
    return Envelope(
        data=await service.add_note(lead_id, payload, _ip(request)), meta=_meta(request)
    )


@router.get("/trainers")
async def trainers(request: Request, service: Read) -> Envelope[list[TrainerRef]]:
    return Envelope(data=await service.trainers(), meta=_meta(request))


@router.get("/overview")
async def overview(
    request: Request, service: Read, filters: Annotated[AnalyticsFilters, Query()]
) -> Envelope[Overview]:
    return Envelope(data=await service.overview(filters), meta=_meta(request))


@router.get("/analytics/packages")
async def package_analytics(
    request: Request, service: Read, filters: Annotated[AnalyticsFilters, Query()]
) -> Envelope[list[PackageStats]]:
    return Envelope(data=await service.package_analytics(filters), meta=_meta(request))


@router.get("/analytics/sources")
async def source_analytics(
    request: Request, service: Read, filters: Annotated[AnalyticsFilters, Query()]
) -> Envelope[SourceAnalytics]:
    return Envelope(data=await service.source_analytics(filters), meta=_meta(request))


@router.get("/analytics/emirates")
async def emirate_analytics(
    request: Request, service: Read, filters: Annotated[AnalyticsFilters, Query()]
) -> Envelope[list[SegmentStats]]:
    return Envelope(data=await service.emirate_analytics(filters), meta=_meta(request))
