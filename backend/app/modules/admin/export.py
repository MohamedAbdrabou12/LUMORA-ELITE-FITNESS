"""CSV export of leads (admin only). Formula-injection safe; UTF-8 with BOM for Excel."""

import csv
import io
import uuid
from collections.abc import Iterable, Sequence
from typing import Any

from sqlalchemy import select
from sqlalchemy.dialects.postgresql import distinct_on
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.leads.models import MarketingConsent

EXPORT_ROW_LIMIT = 5000
COLUMNS = (
    "created_at",
    "full_name",
    "email",
    "phone",
    "emirate",
    "area",
    "status",
    "source",
    "campaign",
    "latest_package",
    "bookings",
    "assigned_trainer",
    "consent_email",
    "consent_whatsapp",
    "consent_phone",
)
_FORMULA_PREFIXES = ("=", "+", "-", "@", "\t", "\r")


def safe_cell(value: Any) -> str:
    """Neutralize spreadsheet formula injection (OWASP CSV Injection)."""
    text = "" if value is None else str(value)
    return f"'{text}" if text.startswith(_FORMULA_PREFIXES) else text


async def current_consents(
    session: AsyncSession, lead_ids: Sequence[uuid.UUID]
) -> dict[tuple[uuid.UUID, str], bool]:
    if not lead_ids:
        return {}
    rows = await session.execute(
        select(MarketingConsent.lead_id, MarketingConsent.channel, MarketingConsent.granted)
        .where(MarketingConsent.lead_id.in_(lead_ids))
        .order_by(
            MarketingConsent.lead_id,
            MarketingConsent.channel,
            MarketingConsent.created_at.desc(),
        )
        .ext(distinct_on(MarketingConsent.lead_id, MarketingConsent.channel))
    )
    return {(lead_id, channel): granted for lead_id, channel, granted in rows.all()}


def render_csv(rows: Iterable[Sequence[Any]]) -> bytes:
    buffer = io.StringIO()
    writer = csv.writer(buffer, lineterminator="\r\n")
    writer.writerow(COLUMNS)
    for row in rows:
        writer.writerow([safe_cell(v) for v in row])
    return ("﻿" + buffer.getvalue()).encode("utf-8")
