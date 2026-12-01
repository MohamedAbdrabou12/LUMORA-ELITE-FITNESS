"""Standard response envelopes: success {"data": ..., "meta": {...}} and the error envelope."""

from typing import Any

from fastapi import Request
from pydantic import BaseModel, Field


class Meta(BaseModel):
    request_id: str | None = None


class Envelope[T](BaseModel):
    data: T
    meta: Meta


def envelope[T](request: Request, data: T, **meta: Any) -> dict[str, Any]:
    return {
        "data": data,
        "meta": {"request_id": getattr(request.state, "request_id", None), **meta},
    }


class ErrorDetail(BaseModel):
    field: str = Field(examples=["phone"])
    message: str = Field(examples=["Enter a valid UAE or international number."])


class ErrorBody(BaseModel):
    code: str = Field(
        description="Stable machine-readable code, e.g. VALIDATION_ERROR, UNAUTHENTICATED.",
        examples=["VALIDATION_ERROR"],
    )
    message: str = Field(
        description="Human-readable, safe to show.", examples=["Some fields are invalid."]
    )
    details: list[ErrorDetail] = Field(description="Per-field problems; empty when not relevant.")


class ErrorEnvelope(BaseModel):
    """Every error response: {"error": {"code", "message", "details"}, "meta": {...}}.

    Documentation only; the exception handlers in app.core.errors produce this shape.
    """

    error: ErrorBody
    meta: Meta


_ERROR_DESCRIPTIONS = {
    400: "Request rejected (`BAD_REQUEST`, or a specific code such as `INVALID_CODE`).",
    401: "Not signed in or the session expired (`UNAUTHENTICATED`).",
    403: "Signed in without the required role (`FORBIDDEN`), or a failed CSRF/origin check "
    "(`CSRF_FAILED`).",
    404: "Not found, or not visible to the caller (`NOT_FOUND`).",
    409: "Conflicts with the current state (`CONFLICT`).",
    422: "Invalid input (`VALIDATION_ERROR`); `details` lists the fields.",
    429: "Too many requests (`RATE_LIMITED`); see the `Retry-After` header.",
    503: "A dependency is temporarily unavailable (`SERVICE_UNAVAILABLE`).",
}


def error_responses(*status_codes: int) -> dict[int | str, dict[str, Any]]:
    """OpenAPI `responses={...}` entries for the given error statuses, using ErrorEnvelope."""
    return {
        code: {"model": ErrorEnvelope, "description": _ERROR_DESCRIPTIONS[code]}
        for code in status_codes
    }
