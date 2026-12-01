"""Import every ORM model so Base.metadata is complete (used by Alembic)."""

from app.db.base import Base

__all__ = ["Base"]
