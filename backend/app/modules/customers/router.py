"""/api/v1/me: the signed-in customer's own data only."""

from typing import Annotated

from fastapi import APIRouter, Depends, Request
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import Settings, get_settings
from app.core.responses import Envelope, Meta, error_responses
from app.core.security import keyed_hash
from app.db.session import get_session
from app.modules.auth.dependencies import AuthContext, require_auth, require_csrf
from app.modules.customers.schemas import ConsentPreferences, MyBooking, ProfileOut, ProfileUpdate
from app.modules.customers.service import CustomerService, profile

router = APIRouter(prefix="/me", tags=["me"])

Auth = Annotated[AuthContext, Depends(require_auth)]
AuthCsrf = Annotated[AuthContext, Depends(require_csrf)]


def get_customer_service(
    session: Annotated[AsyncSession, Depends(get_session)],
    settings: Annotated[Settings, Depends(get_settings)],
) -> CustomerService:
    return CustomerService(session, settings)


Service = Annotated[CustomerService, Depends(get_customer_service)]


def _meta(request: Request) -> Meta:
    return Meta(request_id=getattr(request.state, "request_id", None))


def _ip(request: Request) -> bytes:
    return keyed_hash(request.client.host if request.client else "unknown", purpose="ip")


@router.get(
    "",
    summary="Get my profile",
    description="The signed-in user's profile.",
    responses=error_responses(401),
)
async def get_me(request: Request, auth: Auth) -> Envelope[ProfileOut]:
    return Envelope(data=profile(auth.user), meta=_meta(request))


@router.patch(
    "",
    summary="Update my profile",
    description="Change name and/or phone. Requires the `X-CSRF-Token` header.",
    responses=error_responses(401, 403, 422),
)
async def update_me(
    payload: ProfileUpdate, request: Request, auth: AuthCsrf, service: Service
) -> Envelope[ProfileOut]:
    return Envelope(
        data=await service.update_profile(auth.user, payload, _ip(request)), meta=_meta(request)
    )


@router.get(
    "/bookings",
    summary="List my booking requests",
    description="Booking requests linked to the signed-in user, newest first. Internal notes "
    "and the sales pipeline status are never included.",
    responses=error_responses(401),
)
async def my_bookings(request: Request, auth: Auth, service: Service) -> Envelope[list[MyBooking]]:
    return Envelope(data=await service.bookings(auth.user), meta=_meta(request))


@router.get(
    "/consents",
    summary="Get my marketing preferences",
    description="Current opt-in per channel (email, WhatsApp, phone).",
    responses=error_responses(401),
)
async def my_consents(
    request: Request, auth: Auth, service: Service
) -> Envelope[ConsentPreferences]:
    return Envelope(data=await service.consents(auth.user), meta=_meta(request))


@router.put(
    "/consents",
    summary="Update my marketing preferences",
    description="Set the opt-in for every channel. Each change is appended to the consent "
    "ledger. Returns 404 when the user has no lead yet. Requires the `X-CSRF-Token` header.",
    responses=error_responses(401, 403, 404, 422),
)
async def update_my_consents(
    payload: ConsentPreferences, request: Request, auth: AuthCsrf, service: Service
) -> Envelope[ConsentPreferences]:
    return Envelope(
        data=await service.update_consents(auth.user, payload, _ip(request)),
        meta=_meta(request),
    )
