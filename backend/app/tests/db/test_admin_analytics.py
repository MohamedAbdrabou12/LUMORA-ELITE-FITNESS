"""Admin analytics: SQL aggregates, trainer scoping and access control (#33).

The test database is shared with other tests, so admin-wide numbers are asserted as deltas
(before vs after creating leads) or on segments only these tests create.
"""

import uuid
from datetime import UTC, datetime, timedelta
from typing import Any

import pytest
from httpx import AsyncClient
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncEngine

from app.modules.notifications.email import MemoryEmailBackend
from app.tests.conftest import make_client
from app.tests.db.conftest import pytestmark  # noqa: F401
from app.tests.db.test_admin_api import create_lead, lead_id_for, staff_client
from app.tests.db.test_auth_api import outbox  # noqa: F401
from app.tests.db.test_bookings_api import unique_ip

STATUSES = {"NEW", "CONTACTED", "INTERESTED", "BOOKING_REQUESTED", "CONVERTED", "LOST"}
ANALYTICS = [
    "/api/v1/admin/overview",
    "/api/v1/admin/analytics/packages",
    "/api/v1/admin/analytics/sources",
    "/api/v1/admin/analytics/emirates",
]


async def get_data(ac: AsyncClient, path: str, **params: Any) -> Any:
    r = await ac.get(path, params=params)
    assert r.status_code == 200, r.text
    body = r.json()
    assert "request_id" in body["meta"]
    return body["data"]


def by_key(rows: list[dict[str, Any]], field: str = "key") -> dict[Any, dict[str, Any]]:
    return {row[field]: row for row in rows}


async def convert(engine: AsyncEngine, lead_id: str, package: str) -> None:
    async with engine.begin() as conn:
        await conn.execute(
            text(
                "UPDATE leads SET status = 'CONVERTED', "
                "converted_package_id = (SELECT id FROM packages WHERE code = :p) "
                "WHERE id = CAST(:l AS uuid)"
            ),
            {"p": package, "l": lead_id},
        )


async def assign(engine: AsyncEngine, lead_id: str, trainer_id: str | None) -> None:
    async with engine.begin() as conn:
        await conn.execute(
            text(
                "UPDATE leads SET assigned_trainer_id = CAST(:t AS uuid) "
                "WHERE id = CAST(:l AS uuid)"
            ),
            {"t": trainer_id, "l": lead_id},
        )


@pytest.mark.parametrize("path", ANALYTICS)
async def test_anonymous_401_and_customer_403(
    app_engine: AsyncEngine,
    outbox: MemoryEmailBackend,  # noqa: F811
    path: str,
) -> None:
    async with make_client(unique_ip()) as anon:
        assert (await anon.get(path)).status_code == 401
    async with staff_client(app_engine, outbox, "customer") as (customer, _):
        r = await customer.get(path)
    assert r.status_code == 403
    assert r.json()["error"]["code"] == "FORBIDDEN"


async def test_admin_overview_counts_new_leads_and_bookings(
    app_engine: AsyncEngine,
    outbox: MemoryEmailBackend,  # noqa: F811
) -> None:
    async with staff_client(app_engine, outbox, "admin") as (admin, _):
        before = await get_data(admin, "/api/v1/admin/overview")
        converted = await lead_id_for(app_engine, await create_lead())
        await create_lead()
        await convert(app_engine, converted, "gold")
        after = await get_data(admin, "/api/v1/admin/overview")

    assert set(before["leads_by_status"]) == STATUSES  # zero-filled, all six statuses
    assert after["total_leads"] - before["total_leads"] == 2
    assert after["total_bookings"] - before["total_bookings"] == 2
    for window in ("new_leads", "new_bookings"):
        for days in ("last_7_days", "last_30_days"):
            assert after[window][days] - before[window][days] == 2
    status_delta = {s: after["leads_by_status"][s] - before["leads_by_status"][s] for s in STATUSES}
    assert status_delta == {**dict.fromkeys(STATUSES, 0), "NEW": 1, "CONVERTED": 1}
    assert sum(after["leads_by_status"].values()) == after["total_leads"]


async def test_date_window_filters_and_validation(
    app_engine: AsyncEngine,
    outbox: MemoryEmailBackend,  # noqa: F811
) -> None:
    await create_lead()
    future = (datetime.now(UTC) + timedelta(days=1)).isoformat()
    past = "2000-01-01T00:00:00Z"
    async with staff_client(app_engine, outbox, "admin") as (admin, _):
        empty = await get_data(admin, "/api/v1/admin/overview", created_from=future)
        old = await get_data(admin, "/api/v1/admin/analytics/emirates", created_to=past)
        packages = await get_data(admin, "/api/v1/admin/analytics/packages", created_from=future)
        reversed_window = await admin.get(
            "/api/v1/admin/overview", params={"created_from": future, "created_to": past}
        )
        bad_date = await admin.get("/api/v1/admin/overview", params={"created_from": "soon"})

    assert empty["total_leads"] == 0
    assert empty["total_bookings"] == 0
    assert empty["leads_by_status"] == dict.fromkeys(STATUSES, 0)
    assert all(row["leads"] == 0 for row in old)
    assert {"silver", "gold", "platinum"} <= {p["package"] for p in packages}
    assert all(p["bookings"] == 0 and p["converted_leads"] == 0 for p in packages)
    assert reversed_window.status_code == 422
    assert bad_date.status_code == 422


async def test_admin_package_source_and_emirate_breakdowns(
    app_engine: AsyncEngine,
    outbox: MemoryEmailBackend,  # noqa: F811
) -> None:
    source = f"test-src-{uuid.uuid4().hex[:8]}"
    campaign = f"test-cmp-{uuid.uuid4().hex[:8]}"
    attribution = {"utm_source": source, "utm_campaign": campaign}
    async with staff_client(app_engine, outbox, "admin") as (admin, _):
        packages_before = by_key(
            await get_data(admin, "/api/v1/admin/analytics/packages"), "package"
        )
        emirates_before = by_key(await get_data(admin, "/api/v1/admin/analytics/emirates"))

        won = await lead_id_for(
            app_engine,
            await create_lead(package_code="platinum", emirate="fujairah", attribution=attribution),
        )
        await create_lead(package_code="platinum", emirate="fujairah", attribution=attribution)
        await create_lead(package_code="silver", country="GB", emirate=None)
        await convert(app_engine, won, "platinum")

        packages = by_key(await get_data(admin, "/api/v1/admin/analytics/packages"), "package")
        sources = await get_data(admin, "/api/v1/admin/analytics/sources")
        emirates = await get_data(admin, "/api/v1/admin/analytics/emirates")

    def package_delta(code: str, field: str) -> int:
        return int(packages[code][field] - packages_before[code][field])

    assert package_delta("platinum", "bookings") == 2
    assert package_delta("platinum", "converted_leads") == 1
    assert package_delta("silver", "bookings") == 1
    assert package_delta("gold", "bookings") == 0

    assert by_key(sources["by_source"])[source] == {"key": source, "leads": 2, "converted": 1}
    assert by_key(sources["by_campaign"])[campaign] == {"key": campaign, "leads": 2, "converted": 1}

    keys = [row["key"] for row in emirates]
    assert keys[-1] == "unknown"
    assert len(keys) == len(set(keys)) == 8  # seven emirates plus "unknown", zero-filled
    emirates_after = by_key(emirates)
    assert emirates_after["fujairah"]["leads"] - emirates_before["fujairah"]["leads"] == 2
    assert emirates_after["fujairah"]["converted"] - emirates_before["fujairah"]["converted"] == 1
    assert emirates_after["unknown"]["leads"] - emirates_before["unknown"]["leads"] == 1


async def test_trainer_sees_only_assigned_lead_aggregates(
    app_engine: AsyncEngine,
    outbox: MemoryEmailBackend,  # noqa: F811
) -> None:
    source = f"test-src-{uuid.uuid4().hex[:8]}"
    mine = await lead_id_for(
        app_engine,
        await create_lead(package_code="gold", emirate="ajman", attribution={"utm_source": source}),
    )
    # Same source, not assigned: must stay invisible to the trainer.
    await create_lead(package_code="gold", emirate="ajman", attribution={"utm_source": source})
    async with staff_client(app_engine, outbox, "trainer") as (trainer, tid):
        await assign(app_engine, mine, tid)
        await convert(app_engine, mine, "gold")
        overview = await get_data(trainer, "/api/v1/admin/overview")
        packages = by_key(await get_data(trainer, "/api/v1/admin/analytics/packages"), "package")
        sources = await get_data(trainer, "/api/v1/admin/analytics/sources")
        emirates = by_key(await get_data(trainer, "/api/v1/admin/analytics/emirates"))

    assert overview["total_leads"] == 1
    assert overview["total_bookings"] == 1
    assert overview["new_leads"] == {"last_7_days": 1, "last_30_days": 1}
    assert overview["leads_by_status"] == {**dict.fromkeys(STATUSES, 0), "CONVERTED": 1}
    assert packages["gold"] == {"package": "gold", "bookings": 1, "converted_leads": 1}
    assert sum(p["bookings"] for p in packages.values()) == 1
    assert sources["by_source"] == [{"key": source, "leads": 1, "converted": 1}]
    assert sources["by_campaign"] == [{"key": None, "leads": 1, "converted": 1}]
    assert emirates["ajman"] == {"key": "ajman", "leads": 1, "converted": 1}
    assert sum(e["leads"] for e in emirates.values()) == 1


async def test_trainer_without_assignments_sees_zeroes(
    app_engine: AsyncEngine,
    outbox: MemoryEmailBackend,  # noqa: F811
) -> None:
    await create_lead()
    async with staff_client(app_engine, outbox, "trainer") as (trainer, _):
        overview = await get_data(trainer, "/api/v1/admin/overview")
        sources = await get_data(trainer, "/api/v1/admin/analytics/sources")
    assert overview["total_leads"] == 0
    assert overview["leads_by_status"] == dict.fromkeys(STATUSES, 0)
    assert sources == {"by_source": [], "by_campaign": []}
