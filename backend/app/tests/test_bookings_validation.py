"""Booking validation and anti-spam checks that reject before touching the database."""

import time
from typing import Any

import pytest
from httpx import AsyncClient
from pydantic import ValidationError

from app.modules.bookings.schemas import BookingCreate


def valid_payload(**overrides: Any) -> dict[str, Any]:
    payload: dict[str, Any] = {
        "full_name": "Sara Ahmed",
        "email": "sara@example.com",
        "phone": "050 123 4567",
        "emirate": "dubai",
        "area": "Dubai Marina",
        "location_type": "home",
        "fitness_goal": "strength",
        "package_code": "gold",
        "preferred_schedule": {"days": ["mon", "wed"], "time_windows": ["morning"]},
        "marketing_consent": {"whatsapp": True},
        "form_started_at": int((time.time() - 60) * 1000),
    }
    payload.update(overrides)
    return payload


def test_uae_local_phone_is_normalized_to_e164() -> None:
    model = BookingCreate.model_validate(valid_payload(phone="050 123 4567"))
    assert model.phone == "+971501234567"


def test_international_phone_kept() -> None:
    model = BookingCreate.model_validate(valid_payload(phone="+44 20 7946 0958"))
    assert model.phone == "+442079460958"


def test_marketing_consent_defaults_off() -> None:
    model = BookingCreate.model_validate(valid_payload(marketing_consent={}))
    assert model.marketing_consent.model_dump() == {
        "email": False,
        "whatsapp": False,
        "phone": False,
    }


def test_name_whitespace_collapsed() -> None:
    model = BookingCreate.model_validate(valid_payload(full_name="  Sara    Ahmed "))
    assert model.full_name == "Sara Ahmed"


@pytest.mark.parametrize(
    ("overrides", "field"),
    [
        ({"phone": "12345"}, "phone"),
        ({"email": "not-an-email"}, "email"),
        ({"full_name": "12345"}, "full_name"),
        ({"emirate": None}, "emirate"),  # required for UAE
        ({"emirate": "doha"}, "emirate"),
        ({"fitness_goal": "lose 10kg in a week"}, "fitness_goal"),
        ({"notes": "x" * 1001}, "notes"),
        ({"package_code": "GOLD!"}, "package_code"),
        ({"preferred_schedule": {"days": ["someday"]}}, "preferred_schedule"),
        ({"unexpected": "field"}, "unexpected"),
    ],
)
async def test_invalid_input_returns_422(
    client: AsyncClient, overrides: dict[str, Any], field: str
) -> None:
    response = await client.post("/api/v1/bookings", json=valid_payload(**overrides))
    assert response.status_code == 422
    body = response.json()
    assert body["error"]["code"] == "VALIDATION_ERROR"
    assert any(
        field in d["field"] or field in d["message"].lower() for d in body["error"]["details"]
    )


def test_emirate_optional_outside_uae() -> None:
    model = BookingCreate.model_validate(
        valid_payload(country="GB", emirate=None, phone="+44 20 7946 0958")
    )
    assert model.emirate is None


async def test_honeypot_rejected(client: AsyncClient) -> None:
    response = await client.post("/api/v1/bookings", json=valid_payload(website="http://spam"))
    assert response.status_code == 400
    assert response.json()["error"]["code"] == "BAD_REQUEST"


async def test_too_fast_submission_rejected(client: AsyncClient) -> None:
    response = await client.post(
        "/api/v1/bookings", json=valid_payload(form_started_at=int(time.time() * 1000))
    )
    assert response.status_code == 400


async def test_invalid_idempotency_key_rejected(client: AsyncClient) -> None:
    response = await client.post(
        "/api/v1/bookings", json=valid_payload(), headers={"Idempotency-Key": "bad key!"}
    )
    assert response.status_code == 422


def test_validation_error_type() -> None:
    with pytest.raises(ValidationError):
        BookingCreate.model_validate(valid_payload(emirate=None))
