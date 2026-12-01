"""Booking submission end-to-end against PostgreSQL (least-privilege app role)."""

import re
import uuid
from typing import Any

from httpx import AsyncClient
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncEngine

from app.tests.conftest import make_client
from app.tests.db.conftest import TEST_EMAIL_DOMAIN, TEST_EMAIL_PREFIX, pytestmark  # noqa: F401
from app.tests.test_bookings_validation import valid_payload

REF = re.compile(r"^LUM-[2-9A-HJKMNP-TV-Z]{6}$")


def unique_email() -> str:
    return f"{TEST_EMAIL_PREFIX}{uuid.uuid4().hex[:12]}@{TEST_EMAIL_DOMAIN}"


def unique_phone() -> str:
    return f"+97150{uuid.uuid4().int % 10_000_000:07d}"


def unique_ip() -> str:
    n = uuid.uuid4().int
    return f"10.{n % 250}.{(n >> 8) % 250}.{(n >> 16) % 250 + 1}"


async def submit(ac: AsyncClient, **overrides: Any) -> Any:
    headers = overrides.pop("headers", {})
    return await ac.post("/api/v1/bookings", json=valid_payload(**overrides), headers=headers)


async def fetch(engine: AsyncEngine, sql: str, **params: Any) -> list[Any]:
    async with engine.connect() as conn:
        return list((await conn.execute(text(sql), params)).all())


async def test_new_submission_creates_lead_booking_consent_and_audit(
    app_engine: AsyncEngine,
) -> None:
    email = unique_email()
    async with make_client(unique_ip()) as ac:
        response = await submit(ac, email=email, phone=unique_phone())
    assert response.status_code == 201, response.text
    data = response.json()["data"]
    assert REF.match(data["reference"])
    assert data["status"] == "submitted"
    assert "not confirmed" in data["message"]

    [(lead_id, status, source)] = await fetch(
        app_engine,
        "SELECT id, status::text, first_source FROM leads WHERE email_normalized = :e",
        e=email,
    )
    assert (status, source) == ("NEW", "website")
    [(b_status, goal, ip_hash, schedule)] = await fetch(
        app_engine,
        "SELECT status, fitness_goal, ip_hash, preferred_schedule FROM bookings WHERE lead_id = :l",
        l=lead_id,
    )
    assert (b_status, goal) == ("submitted", "strength")
    assert ip_hash is not None
    assert len(ip_hash) == 32  # HMAC, never the raw IP
    assert schedule == {"days": ["mon", "wed"], "time_windows": ["morning"]}

    consents = dict(
        await fetch(
            app_engine,
            "SELECT channel, granted FROM marketing_consents WHERE lead_id = :l",
            l=lead_id,
        )
    )
    assert consents == {"email": False, "whatsapp": True, "phone": False}

    actions = sorted(
        r[0]
        for r in await fetch(
            app_engine,
            "SELECT action FROM activity_logs WHERE entity_id = :l OR "
            "entity_id IN (SELECT id FROM bookings WHERE lead_id = :l)",
            l=lead_id,
        )
    )
    assert actions == ["booking.created", "lead.created"]


async def test_repeat_by_phone_attaches_to_same_lead(app_engine: AsyncEngine) -> None:
    phone = unique_phone()
    async with make_client(unique_ip()) as ac:
        first = await submit(ac, email=unique_email(), phone=phone, fitness_goal="strength")
        second = await submit(ac, email=unique_email(), phone=phone, fitness_goal="mobility")
    assert first.status_code == second.status_code == 201
    rows = await fetch(
        app_engine,
        "SELECT count(DISTINCT l.id), count(b.id) FROM leads l "
        "JOIN bookings b ON b.lead_id = l.id WHERE l.phone_e164 = :p",
        p=phone,
    )
    assert rows == [(1, 2)]


async def test_idempotency_key_returns_original_booking(app_engine: AsyncEngine) -> None:
    email = unique_email()
    key = uuid.uuid4().hex
    async with make_client(unique_ip()) as ac:
        first = await submit(
            ac, email=email, phone=unique_phone(), headers={"Idempotency-Key": key}
        )
        replay = await submit(
            ac,
            email=email,
            phone=unique_phone(),
            fitness_goal="mobility",
            headers={"Idempotency-Key": key},
        )
    assert first.status_code == 201
    assert replay.status_code == 200
    assert replay.json()["data"]["reference"] == first.json()["data"]["reference"]


async def test_duplicate_submission_within_window_is_not_duplicated(
    app_engine: AsyncEngine,
) -> None:
    email, phone = unique_email(), unique_phone()
    async with make_client(unique_ip()) as ac:
        first = await submit(ac, email=email, phone=phone)
        again = await submit(ac, email=email, phone=phone)
    assert again.status_code == 200
    assert again.json()["data"]["reference"] == first.json()["data"]["reference"]
    [(count,)] = await fetch(
        app_engine,
        "SELECT count(*) FROM bookings b JOIN leads l ON l.id = b.lead_id "
        "WHERE l.email_normalized = :e",
        e=email,
    )
    assert count == 1


async def test_status_rules_on_repeat_booking(app_engine: AsyncEngine) -> None:
    email, phone = unique_email(), unique_phone()
    async with make_client(unique_ip()) as ac:
        await submit(ac, email=email, phone=phone, fitness_goal="strength")
        await submit(ac, email=email, phone=phone, fitness_goal="mobility")
        [(status,)] = await fetch(
            app_engine, "SELECT status::text FROM leads WHERE email_normalized = :e", e=email
        )
        assert status == "NEW"  # uncontacted leads stay NEW (ADR-016)

        async with app_engine.begin() as conn:
            await conn.execute(
                text("UPDATE leads SET status = 'CONTACTED' WHERE email_normalized = :e"),
                {"e": email},
            )
        await submit(ac, email=email, phone=phone, fitness_goal="weight_loss")
    [(status, lead_id)] = await fetch(
        app_engine, "SELECT status::text, id FROM leads WHERE email_normalized = :e", e=email
    )
    assert status == "BOOKING_REQUESTED"
    changes = await fetch(
        app_engine,
        "SELECT metadata->>'from', metadata->>'to' FROM activity_logs "
        "WHERE entity_id = :l AND action = 'lead.status_changed'",
        l=lead_id,
    )
    assert changes == [("CONTACTED", "BOOKING_REQUESTED")]


async def test_consent_change_is_appended(app_engine: AsyncEngine) -> None:
    email, phone = unique_email(), unique_phone()
    async with make_client(unique_ip()) as ac:
        await submit(ac, email=email, phone=phone, marketing_consent={"whatsapp": True})
        await submit(
            ac,
            email=email,
            phone=phone,
            fitness_goal="mobility",
            marketing_consent={"whatsapp": False},
        )
    rows = await fetch(
        app_engine,
        "SELECT c.channel, c.granted FROM marketing_consents c JOIN leads l ON l.id = c.lead_id "
        "WHERE l.email_normalized = :e ORDER BY c.created_at, c.channel",
        e=email,
    )
    # 3 initial choices + 1 change (WhatsApp opt-out); unchanged channels not re-recorded.
    assert len(rows) == 4
    assert rows[-1] == ("whatsapp", False)


async def test_email_rate_limit_returns_429_with_retry_after(app_engine: AsyncEngine) -> None:
    email, phone = unique_email(), unique_phone()
    goals = ["strength", "mobility", "weight_loss", "general_fitness"]
    responses = []
    for goal in goals:
        async with make_client(unique_ip()) as ac:
            responses.append(await submit(ac, email=email, phone=phone, fitness_goal=goal))
    assert [r.status_code for r in responses] == [201, 201, 201, 429]
    assert responses[-1].json()["error"]["code"] == "RATE_LIMITED"
    assert int(responses[-1].headers["Retry-After"]) >= 60


async def test_ip_rate_limit(app_engine: AsyncEngine) -> None:
    async with make_client(unique_ip()) as ac:
        codes = [
            (await submit(ac, email=unique_email(), phone=unique_phone())).status_code
            for _ in range(6)
        ]
    assert codes == [201] * 5 + [429]


async def test_unknown_package_is_rejected(app_engine: AsyncEngine) -> None:
    async with make_client(unique_ip()) as ac:
        response = await submit(
            ac, email=unique_email(), phone=unique_phone(), package_code="diamond"
        )
    assert response.status_code == 422
    assert response.json()["error"]["details"] == [
        {"field": "package_code", "message": "Unknown package."}
    ]
