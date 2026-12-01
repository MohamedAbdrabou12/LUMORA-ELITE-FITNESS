"""Liveness and readiness probes."""

from typing import Annotated, Any

import structlog
from fastapi import APIRouter, Depends, Request
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.errors import ServiceUnavailableError
from app.core.responses import envelope, error_responses
from app.db.session import get_session

router = APIRouter(prefix="/health", tags=["health"])
log = structlog.get_logger(__name__)


@router.get(
    "/live",
    summary="Liveness probe",
    description="Returns 200 while the process is running. Dependencies are not checked.",
)
async def live(request: Request) -> dict[str, Any]:
    return envelope(request, {"status": "ok"})


@router.get(
    "/ready",
    summary="Readiness probe",
    description="Returns 200 when the database is reachable, 503 otherwise.",
    responses=error_responses(503),
)
async def ready(
    request: Request, session: Annotated[AsyncSession, Depends(get_session)]
) -> dict[str, Any]:
    try:
        await session.execute(text("SELECT 1"))
    except (SQLAlchemyError, OSError) as exc:
        log.warning("readiness_db_unavailable", error=type(exc).__name__)
        raise ServiceUnavailableError("Database is not reachable.") from exc
    return envelope(request, {"status": "ok", "database": "ok"})
