"""/api/v1/auth: email OTP sign-in, session, logout."""

from datetime import UTC, datetime
from typing import Annotated

from fastapi import APIRouter, Depends, Request, Response, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import Settings, get_settings
from app.core.responses import Envelope, Meta
from app.core.security import keyed_hash
from app.db.session import get_session
from app.modules.auth.dependencies import AuthContext, require_auth, require_csrf
from app.modules.auth.schemas import OtpRequest, OtpRequested, OtpVerify, UserOut
from app.modules.auth.service import AuthService
from app.modules.notifications.email import EmailBackend, get_email_backend
from app.modules.users.models import User

router = APIRouter(prefix="/auth", tags=["auth"])


def get_auth_service(
    session: Annotated[AsyncSession, Depends(get_session)],
    settings: Annotated[Settings, Depends(get_settings)],
    email: Annotated[EmailBackend, Depends(get_email_backend)],
) -> AuthService:
    return AuthService(session, settings, email)


Service = Annotated[AuthService, Depends(get_auth_service)]


def _meta(request: Request) -> Meta:
    return Meta(request_id=getattr(request.state, "request_id", None))


def _ip_hash(request: Request) -> bytes:
    return keyed_hash(request.client.host if request.client else "unknown", purpose="ip")


def _user_out(user: User) -> UserOut:
    return UserOut(
        id=user.id,
        full_name=user.full_name,
        email=user.email,
        phone=user.phone_e164,
        roles=sorted(r.name for r in user.roles),
    )


@router.post("/otp/request", status_code=status.HTTP_202_ACCEPTED)
async def request_code(
    payload: OtpRequest, request: Request, service: Service
) -> Envelope[OtpRequested]:
    await service.request_code(payload, ip_hash=_ip_hash(request))
    return Envelope(data=OtpRequested(), meta=_meta(request))


@router.post("/otp/verify")
async def verify_code(
    payload: OtpVerify,
    request: Request,
    response: Response,
    service: Service,
    settings: Annotated[Settings, Depends(get_settings)],
) -> Envelope[UserOut]:
    issued = await service.verify_code(
        payload, ip_hash=_ip_hash(request), user_agent=request.headers.get("user-agent")
    )
    max_age = max(int((issued.expires_at - datetime.now(UTC)).total_seconds()), 0)
    for name, value, http_only in (
        (settings.session_cookie_name, issued.token, True),
        (settings.csrf_cookie_name, issued.csrf_token, False),  # read by JS, echoed in header
    ):
        response.set_cookie(
            name,
            value,
            max_age=max_age,
            path="/",
            secure=settings.cookie_secure,
            httponly=http_only,
            samesite="lax",
        )
    return Envelope(data=_user_out(issued.user), meta=_meta(request))


@router.get("/session")
async def current_session(
    request: Request, auth: Annotated[AuthContext, Depends(require_auth)]
) -> Envelope[UserOut]:
    return Envelope(data=_user_out(auth.user), meta=_meta(request))


@router.post("/logout", status_code=status.HTTP_204_NO_CONTENT)
async def logout(
    request: Request,
    response: Response,
    service: Service,
    settings: Annotated[Settings, Depends(get_settings)],
    auth: Annotated[AuthContext, Depends(require_csrf)],
) -> None:
    await service.revoke(auth.session, ip_hash=_ip_hash(request))
    response.delete_cookie(settings.session_cookie_name, path="/")
    response.delete_cookie(settings.csrf_cookie_name, path="/")
