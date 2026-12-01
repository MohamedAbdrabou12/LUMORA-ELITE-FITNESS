"""Authentication, CSRF and role dependencies. Default deny: routes opt in explicitly."""

import hmac
from collections.abc import Awaitable, Callable
from dataclasses import dataclass
from datetime import UTC, datetime
from typing import Annotated

from fastapi import Depends, Request, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import Settings, get_settings
from app.core.errors import AppError
from app.db.session import get_session
from app.modules.auth.repository import AuthRepository
from app.modules.auth.service import token_hash
from app.modules.users.models import User, UserSession


class UnauthenticatedError(AppError):
    status_code = status.HTTP_401_UNAUTHORIZED
    code = "UNAUTHENTICATED"


class ForbiddenError(AppError):
    status_code = status.HTTP_403_FORBIDDEN
    code = "FORBIDDEN"


class CsrfError(AppError):
    status_code = status.HTTP_403_FORBIDDEN
    code = "CSRF_FAILED"


@dataclass(frozen=True)
class AuthContext:
    user: User
    session: UserSession

    @property
    def role_names(self) -> frozenset[str]:
        return frozenset(r.name for r in self.user.roles)


async def optional_auth(
    request: Request,
    db: Annotated[AsyncSession, Depends(get_session)],
    settings: Annotated[Settings, Depends(get_settings)],
) -> AuthContext | None:
    token = request.cookies.get(settings.session_cookie_name)
    if not token or len(token) > 128:
        return None
    repo = AuthRepository(db)
    user_session = await repo.session_by_token_hash(token_hash(token), datetime.now(UTC))
    if user_session is None:
        return None
    user = await repo.user_by_id(user_session.user_id)
    if user is None or not user.is_active:
        return None
    return AuthContext(user=user, session=user_session)


async def require_auth(
    auth: Annotated[AuthContext | None, Depends(optional_auth)],
) -> AuthContext:
    if auth is None:
        raise UnauthenticatedError("Please sign in to continue.")
    return auth


async def require_csrf(
    request: Request, auth: Annotated[AuthContext, Depends(require_auth)]
) -> AuthContext:
    """Double-submit check for state-changing requests made with the session cookie."""
    header = request.headers.get("X-CSRF-Token", "")
    if not header or not hmac.compare_digest(token_hash(header), auth.session.csrf_token_hash):
        raise CsrfError("Security check failed. Please refresh the page and try again.")
    return auth


def require_roles(*roles: str) -> Callable[..., Awaitable[AuthContext]]:
    allowed = frozenset(roles)

    async def dependency(auth: Annotated[AuthContext, Depends(require_auth)]) -> AuthContext:
        if not (auth.role_names & allowed):
            raise ForbiddenError("You don't have access to this area.")
        return auth

    return dependency
