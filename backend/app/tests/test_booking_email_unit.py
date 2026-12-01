import pytest

from app.modules.bookings.router import send_received_email
from app.modules.notifications.email import EmailDeliveryError, EmailMessage, MemoryEmailBackend


class FailingBackend:
    def __init__(self, exc: Exception) -> None:
        self.exc = exc

    async def send(self, message: EmailMessage) -> None:
        raise self.exc


async def test_receipt_contains_reference_and_disclaimer() -> None:
    box = MemoryEmailBackend()
    await send_received_email(box, "client@example.com", "Sara Ahmed", "LUM-ABC234")
    [message] = box.outbox
    assert message.to == "client@example.com"
    assert "LUM-ABC234" in message.subject
    assert "not confirmed" in message.text
    assert message.text.startswith("Hi Sara,")


@pytest.mark.parametrize("exc", [EmailDeliveryError("down"), RuntimeError("unexpected")])
async def test_delivery_failures_are_swallowed(exc: Exception) -> None:
    await send_received_email(FailingBackend(exc), "a@example.com", "A", "LUM-ABC234")
