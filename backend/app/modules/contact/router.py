"""Public contact form: POST /api/v1/contact (no account required)."""

from typing import Annotated

from fastapi import APIRouter, Depends, Request, Response, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import Settings, get_settings
from app.core.responses import Envelope, Meta, error_responses
from app.core.security import keyed_hash
from app.db.session import get_session
from app.modules.contact.schemas import ContactCreate, ContactReceived
from app.modules.contact.service import ContactService

router = APIRouter(prefix="/contact", tags=["contact"])


def get_contact_service(
    session: Annotated[AsyncSession, Depends(get_session)],
    settings: Annotated[Settings, Depends(get_settings)],
) -> ContactService:
    return ContactService(session, settings)


@router.post(
    "",
    status_code=status.HTTP_201_CREATED,
    summary="Send a message through the contact form",
    description="Public; no account needed. Creates or reuses the lead, stores the message for "
    "staff and records the marketing consent given. An identical message re-sent within a few "
    "minutes is accepted with 200 and not stored twice. Rate limited per IP and per contact.",
    responses={
        200: {"model": Envelope[ContactReceived], "description": "Duplicate of a recent message."},
        **error_responses(400, 403, 422, 429),
    },
)
async def send_contact_message(
    payload: ContactCreate,
    request: Request,
    response: Response,
    service: Annotated[ContactService, Depends(get_contact_service)],
) -> Envelope[ContactReceived]:
    # Behind a proxy, uvicorn must run with --proxy-headers and trusted forwarded IPs.
    client_ip = request.client.host if request.client else "unknown"
    created = await service.submit(payload, ip_hash=keyed_hash(client_ip, purpose="ip"))
    if not created:
        response.status_code = status.HTTP_200_OK
    return Envelope(
        data=ContactReceived(),
        meta=Meta(request_id=getattr(request.state, "request_id", None)),
    )
