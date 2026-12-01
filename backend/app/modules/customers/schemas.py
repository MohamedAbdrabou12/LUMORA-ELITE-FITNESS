import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field, field_validator

from app.core.phone import normalize_phone


class ProfileOut(BaseModel):
    id: uuid.UUID
    full_name: str
    email: str
    phone: str | None
    roles: list[str]


class ProfileUpdate(BaseModel):
    model_config = ConfigDict(
        extra="forbid",
        str_strip_whitespace=True,
        json_schema_extra={
            "examples": [{"full_name": "Sara Example", "phone": "+971 50 000 0000"}]
        },
    )

    full_name: str | None = Field(default=None, min_length=2, max_length=120)
    phone: str | None = Field(default=None, min_length=6, max_length=32)

    @field_validator("phone")
    @classmethod
    def _phone(cls, value: str | None) -> str | None:
        return None if value is None else normalize_phone(value)

    @field_validator("full_name")
    @classmethod
    def _name(cls, value: str | None) -> str | None:
        if value is None:
            return None
        if not any(ch.isalpha() for ch in value):
            raise ValueError("Enter your full name.")
        return " ".join(value.split())


class BookingPackage(BaseModel):
    code: str
    name: str
    tier_label: str


class MyBooking(BaseModel):
    """Customer-facing view: the booking status only, never internal pipeline data or notes."""

    reference: str
    status: str
    created_at: datetime
    package: BookingPackage | None
    fitness_goal: str
    training_location_type: str
    emirate: str | None
    area: str | None
    preferred_schedule: dict[str, list[str]]


class ConsentPreferences(BaseModel):
    model_config = ConfigDict(
        extra="forbid",
        json_schema_extra={"examples": [{"email": True, "whatsapp": False, "phone": False}]},
    )

    email: bool
    whatsapp: bool
    phone: bool
