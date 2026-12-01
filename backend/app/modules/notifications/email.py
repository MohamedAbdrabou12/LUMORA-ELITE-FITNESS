"""Provider-agnostic transactional email.

Backends:
  console  development only: writes the message to the log (refused in staging/production)
  smtp     any SMTP provider (Google Workspace, SES, Postmark, Resend SMTP…), STARTTLS
  memory   tests: keeps messages in an in-process outbox

Adding an HTTP-API provider means implementing `EmailBackend.send`.
"""

import asyncio
import smtplib
import ssl
from dataclasses import dataclass
from email.message import EmailMessage as MimeMessage
from email.utils import make_msgid
from functools import lru_cache
from typing import Protocol

import structlog

from app.core.config import Settings, get_settings

log = structlog.get_logger(__name__)


@dataclass(frozen=True)
class EmailMessage:
    to: str
    subject: str
    text: str
    html: str | None = None


class EmailDeliveryError(Exception):
    """Raised when a message could not be handed to the provider."""


class EmailBackend(Protocol):
    async def send(self, message: EmailMessage) -> None: ...


class ConsoleEmailBackend:
    async def send(self, message: EmailMessage) -> None:
        # Development only. Printed (not logged through redaction) so developers can read codes.
        print(  # noqa: T201
            f"\n--- EMAIL (console backend) ---\nTo: {message.to}\n"
            f"Subject: {message.subject}\n\n{message.text}\n--- END EMAIL ---\n",
            flush=True,
        )


class MemoryEmailBackend:
    def __init__(self) -> None:
        self.outbox: list[EmailMessage] = []

    async def send(self, message: EmailMessage) -> None:
        self.outbox.append(message)


class SmtpEmailBackend:
    def __init__(self, settings: Settings) -> None:
        self.settings = settings

    def _build(self, message: EmailMessage) -> MimeMessage:
        mime = MimeMessage()
        mime["From"] = self.settings.email_from
        mime["To"] = message.to
        mime["Subject"] = message.subject
        mime["Message-ID"] = make_msgid(
            domain=self.settings.email_from.rsplit("@", 1)[-1].strip(">")
        )
        mime.set_content(message.text)
        if message.html:
            mime.add_alternative(message.html, subtype="html")
        return mime

    def _send_sync(self, mime: MimeMessage) -> None:
        s = self.settings
        with smtplib.SMTP(s.smtp_host, s.smtp_port, timeout=s.smtp_timeout_seconds) as smtp:
            if s.smtp_use_tls:
                smtp.starttls(context=ssl.create_default_context())
            if s.smtp_username:
                smtp.login(s.smtp_username, s.smtp_password.get_secret_value())
            smtp.send_message(mime)

    async def send(self, message: EmailMessage) -> None:
        try:
            await asyncio.to_thread(self._send_sync, self._build(message))
        except (smtplib.SMTPException, OSError) as exc:
            # Never include credentials or message bodies in logs.
            log.warning("email_delivery_failed", error=type(exc).__name__)
            raise EmailDeliveryError("Email could not be sent.") from exc


@lru_cache
def get_email_backend() -> EmailBackend:
    settings = get_settings()
    if settings.email_backend == "smtp":
        return SmtpEmailBackend(settings)
    if settings.email_backend == "memory":
        return MemoryEmailBackend()
    return ConsoleEmailBackend()
