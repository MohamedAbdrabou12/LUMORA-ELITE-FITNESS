"""Standard success envelope: {"data": ..., "meta": {...}}."""

from typing import Any

from fastapi import Request
from pydantic import BaseModel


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
