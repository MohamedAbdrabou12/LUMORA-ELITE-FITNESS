"""Append-only audit trail writer. Callers own the transaction."""

import uuid
from typing import Any

from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.audit.models import ActivityLog


def record(
    session: AsyncSession,
    action: str,
    entity_type: str,
    entity_id: uuid.UUID | None,
    *,
    actor_user_id: uuid.UUID | None = None,
    metadata: dict[str, Any] | None = None,
    ip_hash: bytes | None = None,
) -> None:
    """Never put OTPs, tokens or full personal data in `metadata`."""
    session.add(
        ActivityLog(
            action=action,
            entity_type=entity_type,
            entity_id=entity_id,
            actor_user_id=actor_user_id,
            metadata_=metadata or {},
            ip_hash=ip_hash,
        )
    )
