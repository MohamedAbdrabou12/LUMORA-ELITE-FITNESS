"""Email OTP sign-up/login, sessions and logout against PostgreSQL."""

import re
from datetime import UTC, datetime, timedelta
from typing import Any

import pytest
from httpx import AsyncClient
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncEngine

from app.modules.notifications.email import MemoryEmailBackend, get_email_backend
from app.tests.conftest import make_client
from app.tests.db.conftest import pytestmark  # noqa: F401
from app.tests.db.test_bookings_api import fetch, unique_email, unique_ip, unique_phone

CODE = re.compile(r"sign-in code is: (\d{6})")


@pytest.fixture
def outbox() -> MemoryEmailBackend:
    backend = get_email_backend()
    assert isinstance(backend, MemoryEmailBackend)
    backend.outbox.clear()
    return backend


def last_code(outbox: MemoryEmailBackend, email: str) -> str:
    message = [m for m in outbox.outbox if m.to == email][-1]
    match = CODE.search(message.text)
    assert match
    return match.group(1)


async def signup(ac: AsyncClient, outbox: MemoryEmailBackend, email: str) -> Any:
    r = await ac.post("/api/v1/auth/otp/request", json={"email": email, "purpose": "signup"})
    assert r.status_code == 202
    return await ac.post(
        "/api/v1/auth/otp/verify",
        json={
            "email": email,
            "code": last_code(outbox, email),
            "purpose": "signup",
            "full_name": "Layla Hassan",
            "phone": unique_phone(),
        },
    )


async def backdate_codes(engine: AsyncEngine, email: str, seconds: int = 120) -> None:
    """Skip the resend cooldown without sleeping."""
    async with engine.begin() as conn:
        await conn.execute(
            text(
                "UPDATE otp_codes SET created_at = created_at - make_interval(secs => :s) "
                "WHERE email_normalized = :e"
            ),
            {"s": seconds, "e": email},
        )


async def test_signup_sets_secure_cookies_and_creates_customer(
    app_engine: AsyncEngine, outbox: MemoryEmailBackend
) -> None:
    email = unique_email()
    async with make_client(unique_ip()) as ac:
        response = await signup(ac, outbox, email)
        assert response.status_code == 200, response.text
        user = response.json()["data"]
        assert user["roles"] == ["customer"]
        assert user["full_name"] == "Layla Hassan"

        set_cookie = "\n".join(response.headers.get_list("set-cookie"))
        assert "lumora_session=" in set_cookie
        session_cookie = next(
            c for c in response.headers.get_list("set-cookie") if c.startswith("lumora_session=")
        )
        assert "HttpOnly" in session_cookie
        assert "Secure" in session_cookie
        assert "samesite=lax" in session_cookie.lower()

        me = await ac.get("/api/v1/auth/session")
        assert me.status_code == 200
        assert me.json()["data"]["email"] == email

    [(hash_len, consumed)] = await fetch(
        app_engine,
        "SELECT length(code_hash), consumed_at IS NOT NULL FROM otp_codes "
        "WHERE email_normalized = :e",
        e=email,
    )
    assert (hash_len, consumed) == (32, True)  # stored as HMAC only, single use


async def test_signup_links_existing_lead(
    app_engine: AsyncEngine, outbox: MemoryEmailBackend
) -> None:
    email = unique_email()
    async with make_client(unique_ip()) as ac:
        from app.tests.test_bookings_validation import valid_payload

        booked = await ac.post(
            "/api/v1/bookings", json=valid_payload(email=email, phone=unique_phone())
        )
        assert booked.status_code == 201
        user_id = (await signup(ac, outbox, email)).json()["data"]["id"]
    [(linked,)] = await fetch(
        app_engine, "SELECT user_id::text FROM leads WHERE email_normalized = :e", e=email
    )
    assert linked == user_id


async def test_unknown_email_login_is_indistinguishable(
    app_engine: AsyncEngine, outbox: MemoryEmailBackend
) -> None:
    known = unique_email()
    async with make_client(unique_ip()) as ac:
        await signup(ac, outbox, known)
    await backdate_codes(app_engine, known)
    outbox.outbox.clear()

    unknown = unique_email()
    async with make_client(unique_ip()) as ac:
        r_known = await ac.post("/api/v1/auth/otp/request", json={"email": known})
        r_unknown = await ac.post("/api/v1/auth/otp/request", json={"email": unknown})
    assert r_known.status_code == r_unknown.status_code == 202
    assert r_known.json()["data"] == r_unknown.json()["data"]
    assert [m.to for m in outbox.outbox] == [known]  # nothing sent to the unknown address


async def test_resend_cooldown(app_engine: AsyncEngine, outbox: MemoryEmailBackend) -> None:
    email = unique_email()
    async with make_client(unique_ip()) as ac:
        first = await ac.post(
            "/api/v1/auth/otp/request", json={"email": email, "purpose": "signup"}
        )
        second = await ac.post(
            "/api/v1/auth/otp/request", json={"email": email, "purpose": "signup"}
        )
    assert first.status_code == 202
    assert second.status_code == 429
    assert 1 <= int(second.headers["Retry-After"]) <= 60


async def test_wrong_codes_lock_out_after_max_attempts(
    app_engine: AsyncEngine, outbox: MemoryEmailBackend
) -> None:
    email = unique_email()
    async with make_client(unique_ip()) as ac:
        await ac.post("/api/v1/auth/otp/request", json={"email": email, "purpose": "signup"})
        right = last_code(outbox, email)
        wrong = f"{(int(right) + 1) % 1_000_000:06d}"
        body = {
            "email": email,
            "purpose": "signup",
            "full_name": "Test User",
            "phone": unique_phone(),
        }
        statuses = [
            (await ac.post("/api/v1/auth/otp/verify", json={**body, "code": wrong})).status_code
            for _ in range(5)
        ]
        final = await ac.post("/api/v1/auth/otp/verify", json={**body, "code": right})
    assert statuses == [400] * 5
    assert final.status_code == 400  # correct code no longer accepted
    assert final.json()["error"]["code"] == "INVALID_CODE"


async def test_code_is_single_use_and_expires(
    app_engine: AsyncEngine, outbox: MemoryEmailBackend
) -> None:
    email = unique_email()
    async with make_client(unique_ip()) as ac:
        assert (await signup(ac, outbox, email)).status_code == 200
        code = last_code(outbox, email)
        reuse = await ac.post("/api/v1/auth/otp/verify", json={"email": email, "code": code})
        assert reuse.status_code == 400

        await backdate_codes(app_engine, email)
        await ac.post("/api/v1/auth/otp/request", json={"email": email})
        fresh = last_code(outbox, email)
        async with app_engine.begin() as conn:
            await conn.execute(
                text(
                    "UPDATE otp_codes SET expires_at = :t WHERE email_normalized = :e "
                    "AND consumed_at IS NULL"
                ),
                {"t": datetime.now(UTC) - timedelta(seconds=1), "e": email},
            )
        expired = await ac.post("/api/v1/auth/otp/verify", json={"email": email, "code": fresh})
    assert expired.status_code == 400


async def test_signup_requires_name_and_phone_without_burning_code(
    app_engine: AsyncEngine, outbox: MemoryEmailBackend
) -> None:
    email = unique_email()
    async with make_client(unique_ip()) as ac:
        await ac.post("/api/v1/auth/otp/request", json={"email": email, "purpose": "signup"})
        code = last_code(outbox, email)
        missing = await ac.post(
            "/api/v1/auth/otp/verify", json={"email": email, "code": code, "purpose": "signup"}
        )
        complete = await ac.post(
            "/api/v1/auth/otp/verify",
            json={
                "email": email,
                "code": code,
                "purpose": "signup",
                "full_name": "Nadia K",
                "phone": unique_phone(),
            },
        )
    assert missing.status_code == 400
    assert {d["field"] for d in missing.json()["error"]["details"]} == {"full_name", "phone"}
    assert complete.status_code == 200


async def test_logout_requires_csrf_and_revokes_session(
    app_engine: AsyncEngine, outbox: MemoryEmailBackend
) -> None:
    email = unique_email()
    async with make_client(unique_ip()) as ac:
        await signup(ac, outbox, email)
        no_csrf = await ac.post("/api/v1/auth/logout")
        assert no_csrf.status_code == 403
        assert no_csrf.json()["error"]["code"] == "CSRF_FAILED"

        session_token = ac.cookies.get("lumora_session")
        csrf = ac.cookies.get("lumora_csrf")
        assert session_token
        assert csrf
        bye = await ac.post("/api/v1/auth/logout", headers={"X-CSRF-Token": csrf})
        assert bye.status_code == 204

        ac.cookies.set("lumora_session", session_token)  # replaying the old token fails
        after = await ac.get("/api/v1/auth/session")
    assert after.status_code == 401


async def test_staff_sessions_are_short_lived(
    app_engine: AsyncEngine, outbox: MemoryEmailBackend
) -> None:
    email = unique_email()
    async with make_client(unique_ip()) as ac:
        user_id = (await signup(ac, outbox, email)).json()["data"]["id"]
    async with app_engine.begin() as conn:
        await conn.execute(
            text("INSERT INTO user_roles VALUES (CAST(:u AS uuid), 3)"), {"u": user_id}
        )
    await backdate_codes(app_engine, email)
    async with make_client(unique_ip()) as ac:
        await ac.post("/api/v1/auth/otp/request", json={"email": email})
        r = await ac.post(
            "/api/v1/auth/otp/verify", json={"email": email, "code": last_code(outbox, email)}
        )
    assert sorted(r.json()["data"]["roles"]) == ["admin", "customer"]
    [(hours,)] = await fetch(
        app_engine,
        "SELECT round(extract(epoch FROM expires_at - now()) / 3600) FROM user_sessions "
        "WHERE user_id = CAST(:u AS uuid) ORDER BY created_at DESC LIMIT 1",
        u=user_id,
    )
    assert int(hours) == 12


async def test_inactive_user_cannot_sign_in(
    app_engine: AsyncEngine, outbox: MemoryEmailBackend
) -> None:
    email = unique_email()
    async with make_client(unique_ip()) as ac:
        await signup(ac, outbox, email)
    async with app_engine.begin() as conn:
        await conn.execute(
            text("UPDATE users SET is_active = false WHERE email_normalized = :e"), {"e": email}
        )
    await backdate_codes(app_engine, email)
    outbox.outbox.clear()
    async with make_client(unique_ip()) as ac:
        r = await ac.post("/api/v1/auth/otp/request", json={"email": email})
    assert r.status_code == 202
    assert outbox.outbox == []
