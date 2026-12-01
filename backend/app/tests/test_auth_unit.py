"""Auth behaviour that needs no database: input validation, origin check, unauthenticated."""

import pytest
from httpx import AsyncClient
from pydantic import ValidationError

from app.modules.auth.schemas import OtpVerify
from app.modules.auth.service import token_hash


@pytest.mark.parametrize("code", ["12345", "1234567", "abcdef", "12 456"])
def test_code_must_be_six_digits(code: str) -> None:
    with pytest.raises(ValidationError):
        OtpVerify(email="a@example.com", code=code)


def test_signup_details_normalized() -> None:
    model = OtpVerify(
        email="a@example.com",
        code="123456",
        purpose="signup",
        full_name="  Omar   Saleh ",
        phone="055 123 4567",
    )
    assert model.full_name == "Omar Saleh"
    assert model.phone == "+971551234567"


def test_token_hash_is_sha256() -> None:
    assert len(token_hash("x")) == 32
    assert token_hash("x") != token_hash("y")


async def test_cross_site_post_is_rejected(client: AsyncClient) -> None:
    response = await client.post(
        "/api/v1/auth/otp/request",
        json={"email": "a@example.com"},
        headers={"Origin": "https://evil.example"},
    )
    assert response.status_code == 403
    assert response.json()["error"]["code"] == "CSRF_FAILED"


async def test_cross_site_get_is_not_blocked_by_origin_check(client: AsyncClient) -> None:
    response = await client.get("/api/v1/health/live", headers={"Origin": "https://evil.example"})
    assert response.status_code == 200


async def test_session_without_cookie_is_401(client: AsyncClient) -> None:
    response = await client.get("/api/v1/auth/session")
    assert response.status_code == 401
    assert response.json()["error"]["code"] == "UNAUTHENTICATED"


async def test_logout_without_session_is_401(client: AsyncClient) -> None:
    response = await client.post("/api/v1/auth/logout")
    assert response.status_code == 401
