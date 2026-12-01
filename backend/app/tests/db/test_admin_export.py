"""Admin CSV export against PostgreSQL: access control, injection safety, consent columns."""

import csv
import io

from sqlalchemy.ext.asyncio import AsyncEngine

from app.modules.notifications.email import MemoryEmailBackend
from app.tests.conftest import make_client
from app.tests.db.conftest import pytestmark  # noqa: F401
from app.tests.db.test_admin_api import create_lead, staff_client
from app.tests.db.test_auth_api import outbox  # noqa: F401
from app.tests.db.test_bookings_api import fetch, unique_ip

URL = "/api/v1/admin/leads/export.csv"


async def test_admin_export_is_safe_and_includes_consent(
    app_engine: AsyncEngine,
    outbox: MemoryEmailBackend,  # noqa: F811
) -> None:
    email = await create_lead(
        full_name='=HYPERLINK("http://evil.example","Click")',
        marketing_consent={"whatsapp": True},
        package_code="platinum",
        attribution={"utm_source": "instagram", "utm_campaign": "dec-launch"},
    )
    async with staff_client(app_engine, outbox, "admin") as (admin, _):
        response = await admin.get(URL, params={"q": email})
    assert response.status_code == 200
    assert response.headers["content-type"].startswith("text/csv")
    assert response.headers["cache-control"] == "no-store"
    assert "attachment" in response.headers["content-disposition"]
    assert response.headers["x-export-rows"] == "1"

    rows = list(csv.DictReader(io.StringIO(response.content.decode("utf-8-sig"))))
    assert len(rows) == 1
    row = rows[0]
    assert row["full_name"].startswith("'=")  # neutralized
    assert row["phone"].startswith("'+971")  # '+' also neutralized
    assert (row["consent_email"], row["consent_whatsapp"], row["consent_phone"]) == (
        "no",
        "yes",
        "no",
    )
    assert (row["latest_package"], row["source"], row["campaign"]) == (
        "platinum",
        "instagram",
        "dec-launch",
    )

    audit = await fetch(
        app_engine,
        "SELECT metadata->>'rows', metadata->'filters'->>'q' FROM activity_logs "
        "WHERE action = 'lead.exported' ORDER BY created_at DESC LIMIT 1",
    )
    assert audit == [("1", email)]


async def test_export_denied_to_trainers_customers_and_anonymous(
    app_engine: AsyncEngine,
    outbox: MemoryEmailBackend,  # noqa: F811
) -> None:
    async with make_client(unique_ip()) as anon:
        assert (await anon.get(URL)).status_code == 401
    async with staff_client(app_engine, outbox, "customer") as (customer, _):
        assert (await customer.get(URL)).status_code == 403
    async with staff_client(app_engine, outbox, "trainer") as (trainer, _):
        assert (await trainer.get(URL)).status_code == 403
