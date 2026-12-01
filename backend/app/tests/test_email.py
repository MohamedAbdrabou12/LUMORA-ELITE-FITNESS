import smtplib
from email.message import EmailMessage as MimeMessage
from typing import Any, ClassVar

import pytest
from pydantic import SecretStr, ValidationError

from app.core.config import Settings
from app.modules.notifications.email import (
    ConsoleEmailBackend,
    EmailDeliveryError,
    EmailMessage,
    MemoryEmailBackend,
    SmtpEmailBackend,
)
from app.modules.notifications.templates import booking_received_email, otp_email


class FakeSMTP:
    instances: ClassVar[list["FakeSMTP"]] = []

    def __init__(self, host: str, port: int, timeout: int) -> None:
        self.host, self.port, self.timeout = host, port, timeout
        self.tls = False
        self.login_args: tuple[str, str] | None = None
        self.sent: list[MimeMessage] = []
        FakeSMTP.instances.append(self)

    def __enter__(self) -> "FakeSMTP":
        return self

    def __exit__(self, *_: Any) -> None:
        return None

    def starttls(self, context: Any) -> None:
        self.tls = True

    def login(self, user: str, password: str) -> None:
        self.login_args = (user, password)

    def send_message(self, msg: MimeMessage) -> None:
        self.sent.append(msg)


def smtp_settings(**overrides: Any) -> Settings:
    values: dict[str, Any] = {
        "email_backend": "smtp",
        "email_from": "Lumora <no-reply@lumora.example>",
        "smtp_host": "smtp.example.com",
        "smtp_username": "mailer",
        "smtp_password": SecretStr("pw"),
    }
    values.update(overrides)
    return Settings(**values)


async def test_smtp_backend_uses_starttls_and_auth(monkeypatch: pytest.MonkeyPatch) -> None:
    FakeSMTP.instances.clear()
    monkeypatch.setattr(smtplib, "SMTP", FakeSMTP)
    backend = SmtpEmailBackend(smtp_settings())
    await backend.send(otp_email("client@example.com", "123456", 10))

    smtp = FakeSMTP.instances[-1]
    assert (smtp.host, smtp.port, smtp.tls) == ("smtp.example.com", 587, True)
    assert smtp.login_args == ("mailer", "pw")
    sent = smtp.sent[0]
    assert sent["To"] == "client@example.com"
    assert sent["From"] == "Lumora <no-reply@lumora.example>"
    assert sent["Subject"] == "Your Lumora sign-in code"
    assert sent.is_multipart()  # text + HTML alternative


async def test_smtp_failure_raises_delivery_error(monkeypatch: pytest.MonkeyPatch) -> None:
    class Broken(FakeSMTP):
        def send_message(self, msg: MimeMessage) -> None:
            raise smtplib.SMTPServerDisconnected("gone")

    monkeypatch.setattr(smtplib, "SMTP", Broken)
    with pytest.raises(EmailDeliveryError):
        await SmtpEmailBackend(smtp_settings()).send(EmailMessage("a@example.com", "s", "t"))


async def test_memory_backend_collects_messages() -> None:
    backend = MemoryEmailBackend()
    await backend.send(EmailMessage("a@example.com", "Subject", "Body"))
    assert [m.subject for m in backend.outbox] == ["Subject"]


async def test_console_backend_prints(capsys: pytest.CaptureFixture[str]) -> None:
    await ConsoleEmailBackend().send(EmailMessage("a@example.com", "Hello", "Body text"))
    out = capsys.readouterr().out
    assert "Subject: Hello" in out
    assert "Body text" in out


def test_otp_template_contents() -> None:
    message = otp_email("a@example.com", "654321", 10)
    assert "654321" in message.text
    assert "10 minutes" in message.text
    assert message.html is not None
    assert "654321" in message.html


def test_booking_email_escapes_html_and_never_says_confirmed() -> None:
    message = booking_received_email("a@example.com", "<script>x</script> Smith", "LUM-ABC234")
    assert message.html is not None
    assert "<script>" not in message.html
    assert "&lt;script&gt;" in message.html
    assert "not confirmed" in message.text
    assert "LUM-ABC234" in message.subject


@pytest.mark.parametrize("backend", ["console", "memory"])
def test_production_requires_smtp(backend: str) -> None:
    with pytest.raises(ValidationError, match="email_backend"):
        Settings(
            app_env="production",
            secret_key=SecretStr("k" * 48),
            database_url=SecretStr("postgresql+asyncpg://u:realpw@db/x"),
            email_backend=backend,
        )


def test_production_rejects_smtp_without_tls() -> None:
    with pytest.raises(ValidationError, match="TLS"):
        Settings(
            app_env="production",
            secret_key=SecretStr("k" * 48),
            database_url=SecretStr("postgresql+asyncpg://u:realpw@db/x"),
            email_backend="smtp",
            smtp_use_tls=False,
        )
