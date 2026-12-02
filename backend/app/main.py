"""FastAPI application factory."""

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api import API_V1_PREFIX, api_router
from app.core.config import Settings, get_settings
from app.core.errors import register_exception_handlers
from app.core.logging import configure_logging
from app.core.middleware import OriginCheckMiddleware, RequestContextMiddleware
from app.db.session import dispose_engine

API_DESCRIPTION = """
Backend API for Lumora Elite Fitness: packages, booking requests, customer accounts and the
staff lead pipeline.

**Versioning.** Every route lives under `/api/v1`. Changes within v1 are backwards-compatible;
a breaking change gets a new version prefix.

**Authentication.** Sign in with an emailed one-time code (`/auth/otp/request`, then
`/auth/otp/verify`). Verifying sets an HttpOnly session cookie and a readable CSRF cookie.
Requests that change data while signed in (POST, PUT, PATCH, DELETE) must echo the CSRF
cookie's value in the `X-CSRF-Token` header; cross-site requests with a foreign `Origin` are
rejected. Staff routes under `/admin` need the `admin` or `trainer` role; trainers only see
leads assigned to them.

**Responses.** Success: `{"data": ..., "meta": {"request_id": ...}}`. Errors:
`{"error": {"code", "message", "details": [{"field", "message"}]}, "meta": {...}}` with a
stable `code` such as `VALIDATION_ERROR`, `UNAUTHENTICATED`, `FORBIDDEN`, `CSRF_FAILED`,
`NOT_FOUND`, `CONFLICT` or `RATE_LIMITED` (with `Retry-After`). Every response carries an
`X-Request-ID` header.
"""

OPENAPI_TAGS = [
    {"name": "health", "description": "Liveness and readiness probes for the platform."},
    {"name": "packages", "description": "Public catalogue of training packages and prices."},
    {
        "name": "bookings",
        "description": "Public booking requests (lead capture). A request is not a confirmed "
        "booking until staff contact the client.",
    },
    {
        "name": "contact",
        "description": "Public contact form. Messages are stored for staff and linked to the lead.",
    },
    {"name": "auth", "description": "Email one-time-code sign-in, current session, sign-out."},
    {"name": "me", "description": "The signed-in customer's own profile, bookings and consent."},
    {
        "name": "admin",
        "description": "Staff lead management and dashboard analytics. Admins see all "
        "leads; trainers only their assigned leads, in lists and aggregates alike.",
    },
]


@asynccontextmanager
async def lifespan(_: FastAPI) -> AsyncIterator[None]:
    yield
    await dispose_engine()


def create_app(settings: Settings | None = None) -> FastAPI:
    settings = settings or get_settings()
    configure_logging(settings.log_level, json=settings.app_env != "development")

    docs = settings.api_docs_enabled and not settings.is_production
    app = FastAPI(
        title=settings.app_name,
        version="0.1.0",
        description=API_DESCRIPTION,
        openapi_tags=OPENAPI_TAGS,
        lifespan=lifespan,
        docs_url=f"{API_V1_PREFIX}/docs" if docs else None,
        redoc_url=None,
        openapi_url=f"{API_V1_PREFIX}/openapi.json" if docs else None,
    )

    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins,
        allow_credentials=True,
        allow_methods=["GET", "POST", "PATCH", "PUT", "DELETE"],
        allow_headers=["Content-Type", "X-CSRF-Token", "X-Request-ID", "Idempotency-Key"],
        expose_headers=["X-Request-ID", "Retry-After"],
        max_age=600,
    )
    app.add_middleware(OriginCheckMiddleware, allowed_origins=settings.cors_origins)
    # Added last so it wraps everything, including CORS and error responses.
    app.add_middleware(RequestContextMiddleware, hsts=settings.is_production)

    register_exception_handlers(app)
    app.include_router(api_router)
    return app


app = create_app()
