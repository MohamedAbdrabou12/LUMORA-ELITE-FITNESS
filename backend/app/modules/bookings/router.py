"""Public booking requests: POST /api/v1/bookings (no account required)."""

from typing import Annotated

from fastapi import APIRouter, Depends, Header, Request, Response, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import Settings, get_settings
from app.core.responses import Envelope, Meta
from app.core.security import keyed_hash
from app.db.session import get_session
from app.modules.bookings.schemas import BookingCreate, BookingCreated
from app.modules.bookings.service import BookingService

router = APIRouter(prefix="/bookings", tags=["bookings"])


def get_booking_service(
    session: Annotated[AsyncSession, Depends(get_session)],
    settings: Annotated[Settings, Depends(get_settings)],
) -> BookingService:
    return BookingService(session, settings)


@router.post("", status_code=status.HTTP_201_CREATED)
async def create_booking(
    payload: BookingCreate,
    request: Request,
    response: Response,
    service: Annotated[BookingService, Depends(get_booking_service)],
    idempotency_key: Annotated[
        str | None,
        Header(alias="Idempotency-Key", pattern=r"^[A-Za-z0-9_-]{8,64}$"),
    ] = None,
) -> Envelope[BookingCreated]:
    # Behind a proxy, uvicorn must run with --proxy-headers and trusted forwarded IPs.
    client_ip = request.client.host if request.client else "unknown"
    result = await service.submit(
        payload,
        ip_hash=keyed_hash(client_ip, purpose="ip"),
        idempotency_key=idempotency_key,
    )
    if not result.created:
        response.status_code = status.HTTP_200_OK
    return Envelope(
        data=BookingCreated(reference=result.reference, status="submitted"),
        meta=Meta(request_id=getattr(request.state, "request_id", None)),
    )
