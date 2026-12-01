"""Receipt email is sent once per new booking request (FR-LEAD-09)."""

import uuid

from sqlalchemy.ext.asyncio import AsyncEngine

from app.modules.notifications.email import MemoryEmailBackend
from app.tests.conftest import make_client
from app.tests.db.conftest import pytestmark  # noqa: F401
from app.tests.db.test_auth_api import outbox  # noqa: F401
from app.tests.db.test_bookings_api import unique_email, unique_ip, unique_phone
from app.tests.test_bookings_validation import valid_payload


async def test_one_receipt_per_new_booking(
    app_engine: AsyncEngine,
    outbox: MemoryEmailBackend,  # noqa: F811
) -> None:
    email, phone, key = unique_email(), unique_phone(), uuid.uuid4().hex
    async with make_client(unique_ip()) as ac:
        first = await ac.post(
            "/api/v1/bookings",
            json=valid_payload(email=email, phone=phone),
            headers={"Idempotency-Key": key},
        )
        replay = await ac.post(
            "/api/v1/bookings",
            json=valid_payload(email=email, phone=phone),
            headers={"Idempotency-Key": key},
        )
    assert (first.status_code, replay.status_code) == (201, 200)
    receipts = [m for m in outbox.outbox if m.to == email]
    assert len(receipts) == 1
    assert first.json()["data"]["reference"] in receipts[0].subject
