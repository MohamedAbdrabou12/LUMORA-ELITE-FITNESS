"""Customer self-service (/me) against PostgreSQL, including cross-user isolation."""

from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncEngine

from app.modules.notifications.email import MemoryEmailBackend
from app.tests.conftest import make_client
from app.tests.db.conftest import pytestmark  # noqa: F401
from app.tests.db.test_auth_api import outbox, signup  # noqa: F401  (fixture re-export)
from app.tests.db.test_bookings_api import fetch, unique_email, unique_ip, unique_phone
from app.tests.test_bookings_validation import valid_payload


def csrf(ac: AsyncClient) -> dict[str, str]:
    token = ac.cookies.get("lumora_csrf")
    assert token
    return {"X-CSRF-Token": token}


async def book(ac: AsyncClient, email: str, **overrides: object) -> str:
    response = await ac.post(
        "/api/v1/bookings", json=valid_payload(email=email, phone=unique_phone(), **overrides)
    )
    assert response.status_code == 201, response.text
    return str(response.json()["data"]["reference"])


async def test_customer_sees_only_own_bookings(
    app_engine: AsyncEngine,
    outbox: MemoryEmailBackend,  # noqa: F811
) -> None:
    email_a, email_b = unique_email(), unique_email()
    async with make_client(unique_ip()) as anon:
        ref_a = await book(anon, email_a, package_code="gold")
        ref_b = await book(anon, email_b, package_code="silver")

    async with make_client(unique_ip()) as a:
        assert (await signup(a, outbox, email_a)).status_code == 200
        mine = (await a.get("/api/v1/me/bookings")).json()["data"]
    async with make_client(unique_ip()) as b:
        assert (await signup(b, outbox, email_b)).status_code == 200
        theirs = (await b.get("/api/v1/me/bookings")).json()["data"]

    assert [x["reference"] for x in mine] == [ref_a]
    assert [x["reference"] for x in theirs] == [ref_b]
    assert mine[0]["status"] == "submitted"
    assert mine[0]["package"] == {"code": "gold", "name": "Gold", "tier_label": "Transform"}
    assert "notes" not in mine[0]
    assert "lead_status" not in mine[0]


async def test_profile_update_requires_csrf_and_validates(
    app_engine: AsyncEngine,
    outbox: MemoryEmailBackend,  # noqa: F811
) -> None:
    email = unique_email()
    async with make_client(unique_ip()) as ac:
        await signup(ac, outbox, email)
        no_csrf = await ac.patch("/api/v1/me", json={"full_name": "New Name"})
        bad_phone = await ac.patch("/api/v1/me", json={"phone": "123"}, headers=csrf(ac))
        ok = await ac.patch(
            "/api/v1/me",
            json={"full_name": "  Mariam   Ali ", "phone": "052 765 4321"},
            headers=csrf(ac),
        )
        me = (await ac.get("/api/v1/me")).json()["data"]
    assert no_csrf.status_code == 403
    assert bad_phone.status_code == 422
    assert ok.status_code == 200
    assert (me["full_name"], me["phone"]) == ("Mariam Ali", "+971527654321")
    [(fields,)] = await fetch(
        app_engine,
        "SELECT metadata->'fields' FROM activity_logs WHERE action = 'user.profile_updated' "
        "AND entity_id = CAST(:u AS uuid)",
        u=me["id"],
    )
    assert fields == ["full_name", "phone"]  # field names only, no personal values


async def test_consent_preferences_round_trip(
    app_engine: AsyncEngine,
    outbox: MemoryEmailBackend,  # noqa: F811
) -> None:
    email = unique_email()
    async with make_client(unique_ip()) as ac:
        await book(ac, email, marketing_consent={"whatsapp": True})
        await signup(ac, outbox, email)
        before = (await ac.get("/api/v1/me/consents")).json()["data"]
        put = await ac.put(
            "/api/v1/me/consents",
            json={"email": False, "whatsapp": False, "phone": False},
            headers=csrf(ac),
        )
        after = (await ac.get("/api/v1/me/consents")).json()["data"]
    assert before == {"email": False, "whatsapp": True, "phone": False}
    assert put.status_code == 200
    assert after == {"email": False, "whatsapp": False, "phone": False}
    rows = await fetch(
        app_engine,
        "SELECT c.channel, c.granted, c.source FROM marketing_consents c "
        "JOIN leads l ON l.id = c.lead_id WHERE l.email_normalized = :e "
        "AND c.source = 'dashboard'",
        e=email,
    )
    assert rows == [("whatsapp", False, "dashboard")]  # only the change is appended


async def test_consents_without_any_lead_returns_404(
    app_engine: AsyncEngine,
    outbox: MemoryEmailBackend,  # noqa: F811
) -> None:
    async with make_client(unique_ip()) as ac:
        await signup(ac, outbox, unique_email())
        response = await ac.put(
            "/api/v1/me/consents",
            json={"email": True, "whatsapp": False, "phone": False},
            headers=csrf(ac),
        )
    assert response.status_code == 404
