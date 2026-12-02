"""Contact form submission end-to-end against PostgreSQL (least-privilege app role)."""

from typing import Any

from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncEngine

from app.tests.conftest import make_client
from app.tests.db.conftest import pytestmark  # noqa: F401
from app.tests.db.test_bookings_api import fetch, submit, unique_email, unique_ip, unique_phone
from app.tests.test_contact_validation import contact_payload


async def send(ac: AsyncClient, **overrides: Any) -> Any:
    return await ac.post("/api/v1/contact", json=contact_payload(**overrides))


async def test_new_message_creates_lead_message_consent_and_audit(
    app_engine: AsyncEngine,
) -> None:
    email = unique_email()
    async with make_client(unique_ip()) as ac:
        response = await send(
            ac, email=email, phone=unique_phone(), marketing_consent={"email": True}
        )
    assert response.status_code == 201, response.text
    assert response.json()["data"]["received"] is True

    [(lead_id, status, source)] = await fetch(
        app_engine,
        "SELECT id, status::text, first_source FROM leads WHERE email_normalized = :e",
        e=email,
    )
    assert (status, source) == ("NEW", "contact_form")
    [(message, m_status, ip_hash)] = await fetch(
        app_engine,
        "SELECT message, status, ip_hash FROM contact_messages WHERE lead_id = :l",
        l=lead_id,
    )
    assert message.startswith("Do you have trainers")
    assert m_status == "new"
    assert len(ip_hash) == 32  # HMAC, never the raw IP

    consents = await fetch(
        app_engine,
        "SELECT channel, granted, source FROM marketing_consents WHERE lead_id = :l",
        l=lead_id,
    )
    assert {(c, g) for c, g, _ in consents} == {
        ("email", True),
        ("whatsapp", False),
        ("phone", False),
    }
    assert {s for _, _, s in consents} == {"contact_form"}

    audit = await fetch(
        app_engine,
        "SELECT action, metadata::text FROM activity_logs "
        "WHERE entity_id = :l OR metadata->>'lead_id' = :ls",
        l=lead_id,
        ls=str(lead_id),
    )
    assert sorted(a for a, _ in audit) == ["contact.created", "lead.created"]
    assert all("Do you have trainers" not in m for _, m in audit)  # body never audited


async def test_message_from_existing_booking_lead_reuses_it_without_status_change(
    app_engine: AsyncEngine,
) -> None:
    email, phone = unique_email(), unique_phone()
    async with make_client(unique_ip()) as ac:
        assert (await submit(ac, email=email, phone=phone)).status_code == 201
        response = await send(ac, email=email.upper(), phone=phone)
    assert response.status_code == 201, response.text

    leads = await fetch(
        app_engine,
        "SELECT id, status::text FROM leads WHERE email_normalized = :e",
        e=email,
    )
    assert len(leads) == 1
    [(lead_id, status)] = leads
    assert status == "NEW"  # a contact message never moves the lead through the pipeline
    [(count,)] = await fetch(
        app_engine, "SELECT count(*) FROM contact_messages WHERE lead_id = :l", l=lead_id
    )
    assert count == 1
    # Consent unchanged (all off by default here, WhatsApp on from the booking) -> only
    # the changed WhatsApp channel is appended.
    rows = await fetch(
        app_engine,
        "SELECT channel, granted FROM marketing_consents "
        "WHERE lead_id = :l AND source = 'contact_form'",
        l=lead_id,
    )
    assert rows == [("whatsapp", False)]


async def test_identical_message_resent_is_not_stored_twice(app_engine: AsyncEngine) -> None:
    email, phone = unique_email(), unique_phone()
    async with make_client(unique_ip()) as ac:
        first = await send(ac, email=email, phone=phone)
        second = await send(ac, email=email, phone=phone)
    assert (first.status_code, second.status_code) == (201, 200)
    [(count,)] = await fetch(
        app_engine,
        "SELECT count(*) FROM contact_messages m JOIN leads l ON l.id = m.lead_id "
        "WHERE l.email_normalized = :e",
        e=email,
    )
    assert count == 1


async def test_email_rate_limit(app_engine: AsyncEngine) -> None:
    email, phone = unique_email(), unique_phone()
    async with make_client(unique_ip()) as ac:
        codes = [
            (await send(ac, email=email, phone=phone, message=f"Question number {i}")).status_code
            for i in range(4)
        ]
        limited = await send(ac, email=email, phone=phone, message="One more question")
    assert codes == [201, 201, 201, 429]
    assert limited.json()["error"]["code"] == "RATE_LIMITED"
    assert int(limited.headers["Retry-After"]) > 0


async def test_ip_rate_limit(app_engine: AsyncEngine) -> None:
    async with make_client(unique_ip()) as ac:
        codes = [
            (await send(ac, email=unique_email(), phone=unique_phone())).status_code
            for _ in range(6)
        ]
    assert codes == [201] * 5 + [429]
