"""Public booking requests: POST /api/v1/bookings (no account required)."""

from typing import Annotated

import structlog
from fastapi import APIRouter, BackgroundTasks, Depends, Header, Request, Response, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import Settings, get_settings
from app.core.responses import Envelope, Meta, error_responses
from app.core.security import keyed_hash
from app.db.session import get_session
from app.modules.bookings.schemas import BookingCreate, BookingCreated
from app.modules.bookings.service import BookingService
from app.modules.notifications.email import EmailBackend, EmailDeliveryError, get_email_backend
from app.modules.notifications.templates import booking_received_email

router = APIRouter(prefix="/bookings", tags=["bookings"])
log = structlog.get_logger(__name__)


async def send_received_email(email: EmailBackend, to: str, full_name: str, reference: str) -> None:
    """Transactional receipt (FR-LEAD-09). Failures never affect the stored request."""
    try:
        await email.send(booking_received_email(to, full_name, reference))
    except EmailDeliveryError:
        log.warning("booking_receipt_not_sent", reference=reference)
    except Exception as exc:  # a background task must never crash the worker
        log.warning("booking_receipt_error", reference=reference, error=type(exc).__name__)


def get_booking_service(
    session: Annotated[AsyncSession, Depends(get_session)],
    settings: Annotated[Settings, Depends(get_settings)],
) -> BookingService:
    return BookingService(session, settings)


@router.post(
    "",
    status_code=status.HTTP_201_CREATED,
    summary="Submit a booking request",
    description="Public lead capture; no account needed. Creates or updates the lead, records "
    "the booking request and the consent given, and emails a receipt. This is a request, not "
    "a confirmed booking. Send an `Idempotency-Key` header so a retry returns the original "
    "reference with 200 instead of creating a duplicate. Rate limited per IP and per contact.",
    responses={
        200: {"model": Envelope[BookingCreated], "description": "Replay of an earlier request."},
        **error_responses(400, 403, 422, 429),
    },
)
async def create_booking(
    payload: BookingCreate,
    request: Request,
    response: Response,
    service: Annotated[BookingService, Depends(get_booking_service)],
    email: Annotated[EmailBackend, Depends(get_email_backend)],
    background: BackgroundTasks,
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
    if result.created:
        background.add_task(
            send_received_email, email, str(payload.email), payload.full_name, result.reference
        )
    else:
        response.status_code = status.HTTP_200_OK
    return Envelope(
        data=BookingCreated(reference=result.reference, status="submitted"),
        meta=Meta(request_id=getattr(request.state, "request_id", None)),
    )
