"""Request-ID and security-header middleware (pure ASGI)."""

import re
import uuid

import structlog
from starlette.datastructures import MutableHeaders
from starlette.types import ASGIApp, Message, Receive, Scope, Send

_VALID_REQUEST_ID = re.compile(r"^[A-Za-z0-9._-]{8,64}$")

_SECURITY_HEADERS = {
    "X-Content-Type-Options": "nosniff",
    "X-Frame-Options": "DENY",
    "Referrer-Policy": "strict-origin-when-cross-origin",
    "Permissions-Policy": "camera=(), microphone=(), geolocation=(), payment=()",
    "Cross-Origin-Opener-Policy": "same-origin",
}
# Strict CSP for JSON responses; interactive docs pages are excluded.
_API_CSP = "default-src 'none'; frame-ancestors 'none'"
_DOCS_PATH_SUFFIXES = ("/docs", "/redoc", "/docs/oauth2-redirect")


class RequestContextMiddleware:
    def __init__(self, app: ASGIApp, *, hsts: bool = False) -> None:
        self.app = app
        self.hsts = hsts

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return

        incoming = dict(scope.get("headers") or []).get(b"x-request-id", b"").decode("latin-1")
        rid = incoming if _VALID_REQUEST_ID.match(incoming) else uuid.uuid4().hex
        scope.setdefault("state", {})["request_id"] = rid
        path: str = scope.get("path", "")

        structlog.contextvars.clear_contextvars()
        structlog.contextvars.bind_contextvars(request_id=rid)

        async def send_wrapper(message: Message) -> None:
            if message["type"] == "http.response.start":
                headers = MutableHeaders(scope=message)
                headers["X-Request-ID"] = rid
                for name, value in _SECURITY_HEADERS.items():
                    headers.setdefault(name, value)
                if not path.endswith(_DOCS_PATH_SUFFIXES):
                    headers.setdefault("Content-Security-Policy", _API_CSP)
                    headers.setdefault("Cache-Control", "no-store")
                if self.hsts:
                    headers.setdefault(
                        "Strict-Transport-Security", "max-age=31536000; includeSubDomains"
                    )
            await send(message)

        await self.app(scope, receive, send_wrapper)


_UNSAFE_METHODS = frozenset({"POST", "PUT", "PATCH", "DELETE"})
_CSRF_BODY = (
    b'{"error":{"code":"CSRF_FAILED","message":"Request origin not allowed.","details":[]},'
    b'"meta":{"request_id":null}}'
)


class OriginCheckMiddleware:
    """Reject cross-site state-changing API requests (login CSRF defence, SECURITY_PLAN §2).

    Browsers always send `Origin` on cross-site POSTs; requests without it (server-to-server,
    tests) are allowed. Authenticated mutations additionally require the CSRF header.
    """

    def __init__(self, app: ASGIApp, *, allowed_origins: list[str]) -> None:
        self.app = app
        self.allowed = frozenset(o.rstrip("/") for o in allowed_origins)

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] == "http" and scope.get("method") in _UNSAFE_METHODS:
            origin = dict(scope.get("headers") or []).get(b"origin", b"").decode("latin-1")
            if origin and origin.rstrip("/") not in self.allowed:
                await send(
                    {
                        "type": "http.response.start",
                        "status": 403,
                        "headers": [(b"content-type", b"application/json")],
                    }
                )
                await send({"type": "http.response.body", "body": _CSRF_BODY})
                return
        await self.app(scope, receive, send)
