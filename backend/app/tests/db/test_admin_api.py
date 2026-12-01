"""Admin/trainer lead management and the RBAC permission matrix (#11, #14)."""

import uuid
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from typing import Any

import pytest
from httpx import AsyncClient
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncEngine

from app.modules.notifications.email import MemoryEmailBackend
from app.tests.conftest import make_client
from app.tests.db.conftest import pytestmark  # noqa: F401
from app.tests.db.test_auth_api import backdate_codes, last_code, outbox, signup  # noqa: F401
from app.tests.db.test_bookings_api import fetch, unique_email, unique_ip, unique_phone
from app.tests.test_bookings_validation import valid_payload

ROLE_IDS = {"customer": 1, "trainer": 2, "admin": 3}


async def create_lead(email: str | None = None, **overrides: Any) -> str:
    email = email or unique_email()
    async with make_client(unique_ip()) as ac:
        r = await ac.post(
            "/api/v1/bookings", json=valid_payload(email=email, phone=unique_phone(), **overrides)
        )
    assert r.status_code == 201, r.text
    return email


async def lead_id_for(engine: AsyncEngine, email: str) -> str:
    [(lid,)] = await fetch(
        engine, "SELECT id::text FROM leads WHERE email_normalized = :e", e=email
    )
    return str(lid)


@asynccontextmanager
async def staff_client(
    engine: AsyncEngine, box: MemoryEmailBackend, role: str, *, trainer_name: str | None = None
) -> AsyncIterator[tuple[AsyncClient, str | None]]:
    """Signed-in client for a new user holding `role` (and a trainer profile if trainer)."""
    email = unique_email()
    async with make_client(unique_ip()) as ac:
        user_id = (await signup(ac, box, email)).json()["data"]["id"]
    trainer_id = None
    async with engine.begin() as conn:
        if role != "customer":
            await conn.execute(
                text("INSERT INTO user_roles VALUES (CAST(:u AS uuid), :r)"),
                {"u": user_id, "r": ROLE_IDS[role]},
            )
        if role == "trainer":
            trainer_id = str(uuid.uuid4())
            await conn.execute(
                text(
                    "INSERT INTO trainers (id, user_id, display_name) "
                    "VALUES (CAST(:t AS uuid), CAST(:u AS uuid), :n)"
                ),
                {"t": trainer_id, "u": user_id, "n": trainer_name or "Coach Test"},
            )
    await backdate_codes(engine, email)
    async with make_client(unique_ip()) as ac:
        await ac.post("/api/v1/auth/otp/request", json={"email": email})
        r = await ac.post(
            "/api/v1/auth/otp/verify", json={"email": email, "code": last_code(box, email)}
        )
        assert r.status_code == 200, r.text
        yield ac, trainer_id


def csrf(ac: AsyncClient) -> dict[str, str]:
    token = ac.cookies.get("lumora_csrf")
    assert token
    return {"X-CSRF-Token": token}


ENDPOINTS: list[tuple[str, str, dict[str, Any] | None]] = [
    ("GET", "/api/v1/admin/leads", None),
    ("GET", "/api/v1/admin/leads/{id}", None),
    ("PATCH", "/api/v1/admin/leads/{id}", {"status": "CONTACTED"}),
    ("POST", "/api/v1/admin/leads/{id}/notes", {"body": "Called, no answer."}),
    ("PATCH", "/api/v1/admin/leads/{id}/assignment", {"trainer_id": None}),
    ("GET", "/api/v1/admin/trainers", None),
]


@pytest.mark.parametrize(("method", "path", "body"), ENDPOINTS)
async def test_anonymous_and_customers_are_denied(
    app_engine: AsyncEngine,
    outbox: MemoryEmailBackend,  # noqa: F811
    method: str,
    path: str,
    body: dict[str, Any] | None,
) -> None:
    lead = await lead_id_for(app_engine, await create_lead())
    url = path.format(id=lead)
    async with make_client(unique_ip()) as anon:
        assert (await anon.request(method, url, json=body)).status_code == 401
    async with staff_client(app_engine, outbox, "customer") as (customer, _):
        r = await customer.request(method, url, json=body, headers=csrf(customer))
        assert r.status_code == 403
        assert r.json()["error"]["code"] == "FORBIDDEN"


async def test_admin_full_workflow(app_engine: AsyncEngine, outbox: MemoryEmailBackend) -> None:  # noqa: F811
    email = await create_lead(package_code="gold")
    lead = await lead_id_for(app_engine, email)
    async with staff_client(app_engine, outbox, "trainer", trainer_name="Coach A") as (_, tid):
        pass
    async with staff_client(app_engine, outbox, "admin") as (admin, _):
        listed = (await admin.get("/api/v1/admin/leads", params={"q": email})).json()["data"]
        assert listed["total"] == 1
        assert listed["items"][0]["latest_package"] == "gold"

        no_csrf = await admin.patch(f"/api/v1/admin/leads/{lead}", json={"status": "CONTACTED"})
        assert no_csrf.status_code == 403

        skip = await admin.patch(
            f"/api/v1/admin/leads/{lead}",
            json={"status": "CONVERTED", "converted_package": "gold"},
            headers=csrf(admin),
        )
        assert skip.status_code == 409  # can't jump NEW → CONVERTED

        for status in ("CONTACTED", "INTERESTED", "BOOKING_REQUESTED"):
            r = await admin.patch(
                f"/api/v1/admin/leads/{lead}", json={"status": status}, headers=csrf(admin)
            )
            assert r.status_code == 200, r.text
        missing_pkg = await admin.patch(
            f"/api/v1/admin/leads/{lead}", json={"status": "CONVERTED"}, headers=csrf(admin)
        )
        assert missing_pkg.status_code == 422
        done = await admin.patch(
            f"/api/v1/admin/leads/{lead}",
            json={"status": "CONVERTED", "converted_package": "gold"},
            headers=csrf(admin),
        )
        assert done.status_code == 200
        assert done.json()["data"]["converted_package"] == "gold"
        assert done.json()["data"]["allowed_transitions"] == []

        assigned = await admin.patch(
            f"/api/v1/admin/leads/{lead}/assignment", json={"trainer_id": tid}, headers=csrf(admin)
        )
        assert assigned.json()["data"]["assigned_trainer"]["display_name"] == "Coach A"
        note = await admin.post(
            f"/api/v1/admin/leads/{lead}/notes",
            json={"body": "Prefers mornings."},
            headers=csrf(admin),
        )
        assert note.status_code == 201

        detail = (await admin.get(f"/api/v1/admin/leads/{lead}")).json()["data"]
        trainers = (await admin.get("/api/v1/admin/trainers")).json()["data"]

    assert [n["body"] for n in detail["notes"]] == ["Prefers mornings."]
    actions = [a["action"] for a in detail["activity"]]
    assert actions.count("lead.status_changed") == 4
    assert {"lead.assigned", "lead.note_added", "lead.created", "booking.created"} <= set(actions)
    assert detail["bookings"][0]["package"] == "gold"
    assert any(t["id"] == tid for t in trainers)
    # Note text never enters the audit log.
    rows = await fetch(
        app_engine,
        "SELECT metadata::text FROM activity_logs WHERE action = 'lead.note_added' "
        "AND entity_id = CAST(:l AS uuid)",
        l=lead,
    )
    assert all("mornings" not in r[0] for r in rows)


async def test_trainer_sees_and_edits_only_assigned_leads(
    app_engine: AsyncEngine,
    outbox: MemoryEmailBackend,  # noqa: F811
) -> None:
    mine = await lead_id_for(app_engine, await create_lead())
    other = await lead_id_for(app_engine, await create_lead())
    async with staff_client(app_engine, outbox, "trainer") as (trainer, tid):
        async with app_engine.begin() as conn:
            await conn.execute(
                text(
                    "UPDATE leads SET assigned_trainer_id = CAST(:t AS uuid) "
                    "WHERE id = CAST(:l AS uuid)"
                ),
                {"t": tid, "l": mine},
            )
        listed = (await trainer.get("/api/v1/admin/leads", params={"page_size": 100})).json()
        ids = {item["id"] for item in listed["data"]["items"]}
        assert ids == {mine}

        assert (await trainer.get(f"/api/v1/admin/leads/{other}")).status_code == 404
        guess = await trainer.patch(
            f"/api/v1/admin/leads/{other}", json={"status": "CONTACTED"}, headers=csrf(trainer)
        )
        assert guess.status_code == 404
        note_other = await trainer.post(
            f"/api/v1/admin/leads/{other}/notes", json={"body": "x"}, headers=csrf(trainer)
        )
        assert note_other.status_code == 404

        ok = await trainer.patch(
            f"/api/v1/admin/leads/{mine}", json={"status": "CONTACTED"}, headers=csrf(trainer)
        )
        assert ok.status_code == 200
        lost = await trainer.patch(
            f"/api/v1/admin/leads/{mine}",
            json={"status": "LOST", "lost_reason": "Moved abroad"},
            headers=csrf(trainer),
        )
        assert lost.status_code == 200
        reengage = await trainer.patch(
            f"/api/v1/admin/leads/{mine}", json={"status": "CONTACTED"}, headers=csrf(trainer)
        )
        assert reengage.status_code == 409  # LOST → CONTACTED is admin-only

        assert (
            await trainer.patch(
                f"/api/v1/admin/leads/{mine}/assignment",
                json={"trainer_id": None},
                headers=csrf(trainer),
            )
        ).status_code == 403
        assert (await trainer.get("/api/v1/admin/trainers")).status_code == 403


async def test_trainer_without_profile_sees_nothing(
    app_engine: AsyncEngine,
    outbox: MemoryEmailBackend,  # noqa: F811
) -> None:
    await create_lead()
    email = unique_email()
    async with make_client(unique_ip()) as ac:
        user_id = (await signup(ac, outbox, email)).json()["data"]["id"]
    async with app_engine.begin() as conn:
        await conn.execute(
            text("INSERT INTO user_roles VALUES (CAST(:u AS uuid), 2)"), {"u": user_id}
        )
    await backdate_codes(app_engine, email)
    async with make_client(unique_ip()) as ac:
        await ac.post("/api/v1/auth/otp/request", json={"email": email})
        await ac.post(
            "/api/v1/auth/otp/verify", json={"email": email, "code": last_code(outbox, email)}
        )
        data = (await ac.get("/api/v1/admin/leads")).json()["data"]
    assert data["total"] == 0


async def test_search_escapes_like_wildcards(
    app_engine: AsyncEngine,
    outbox: MemoryEmailBackend,  # noqa: F811
) -> None:
    await create_lead()
    async with staff_client(app_engine, outbox, "admin") as (admin, _):
        everything = await admin.get("/api/v1/admin/leads", params={"q": "%"})
        bad_filter = await admin.get("/api/v1/admin/leads", params={"status": "WON"})
        too_big = await admin.get("/api/v1/admin/leads", params={"page_size": 1000})
    assert everything.json()["data"]["total"] == 0  # '%' is literal, not "match all"
    assert bad_filter.status_code == 422
    assert too_big.status_code == 422


async def test_notes_never_reach_customers(
    app_engine: AsyncEngine,
    outbox: MemoryEmailBackend,  # noqa: F811
) -> None:
    email = await create_lead()
    lead = await lead_id_for(app_engine, email)
    async with staff_client(app_engine, outbox, "admin") as (admin, _):
        await admin.post(
            f"/api/v1/admin/leads/{lead}/notes",
            json={"body": "INTERNAL ONLY"},
            headers=csrf(admin),
        )
    async with make_client(unique_ip()) as customer:
        await signup(customer, outbox, email)
        body = (await customer.get("/api/v1/me/bookings")).text
    assert "INTERNAL ONLY" not in body
