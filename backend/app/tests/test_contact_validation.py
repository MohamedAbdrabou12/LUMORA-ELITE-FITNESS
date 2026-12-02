"""Contact form validation and anti-spam checks that reject before touching the database."""

import time
from typing import Any

import pytest
from httpx import AsyncClient

from app.modules.contact.schemas import ContactCreate


def contact_payload(**overrides: Any) -> dict[str, Any]:
    payload: dict[str, Any] = {
        "full_name": "Sara Ahmed",
        "email": "sara@example.com",
        "phone": "050 123 4567",
        "message": "Do you have trainers available in Dubai Marina on weekends?",
        "form_started_at": int((time.time() - 60) * 1000),
    }
    payload.update(overrides)
    return payload


def test_phone_normalized_and_consent_defaults_off() -> None:
    model = ContactCreate.model_validate(contact_payload())
    assert model.phone == "+971501234567"
    assert model.marketing_consent.model_dump() == {
        "email": False,
        "whatsapp": False,
        "phone": False,
    }


@pytest.mark.parametrize(
    ("overrides", "field"),
    [
        ({"message": "short"}, "message"),
        ({"message": "x" * 2001}, "message"),
        ({"email": "not-an-email"}, "email"),
        ({"phone": "123"}, "phone"),
        ({"full_name": "12345"}, "full_name"),
        ({"unexpected": True}, "unexpected"),
    ],
)
async def test_invalid_input_returns_422(
    client: AsyncClient, overrides: dict[str, Any], field: str
) -> None:
    response = await client.post("/api/v1/contact", json=contact_payload(**overrides))
    assert response.status_code == 422
    body = response.json()
    assert body["error"]["code"] == "VALIDATION_ERROR"
    assert any(field in d["field"] for d in body["error"]["details"])


async def test_honeypot_rejected(client: AsyncClient) -> None:
    response = await client.post("/api/v1/contact", json=contact_payload(website="http://spam"))
    assert response.status_code == 400
    assert response.json()["error"]["code"] == "BAD_REQUEST"


async def test_too_fast_submission_rejected(client: AsyncClient) -> None:
    response = await client.post(
        "/api/v1/contact", json=contact_payload(form_started_at=int(time.time() * 1000))
    )
    assert response.status_code == 400
