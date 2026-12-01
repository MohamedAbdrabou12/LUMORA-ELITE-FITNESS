"""Alembic environment (async). URL resolution order:
1. `-x db_url=...` on the command line, 2. MIGRATIONS_DATABASE_URL (environment or backend/.env),
3. DATABASE_URL.
Migrations should run as the schema-owner role, not the least-privilege app role.
"""

import asyncio
import os

from alembic import context
from sqlalchemy.engine import Connection
from sqlalchemy.ext.asyncio import create_async_engine

from app.core.config import get_settings
from app.db.models import Base

config = context.config
target_metadata = Base.metadata


def _settings_migrations_url() -> str | None:
    """MIGRATIONS_DATABASE_URL from backend/.env (pydantic-settings), if configured."""
    url = get_settings().migrations_database_url
    return url.get_secret_value() if url else None


def _database_url() -> str:
    x_args = context.get_x_argument(as_dictionary=True)
    return (
        x_args.get("db_url")
        or os.environ.get("MIGRATIONS_DATABASE_URL")
        or _settings_migrations_url()
        or get_settings().database_url.get_secret_value()
    )


def run_migrations_offline() -> None:
    context.configure(
        url=_database_url(),
        target_metadata=target_metadata,
        literal_binds=True,
        compare_type=True,
    )
    with context.begin_transaction():
        context.run_migrations()


def _do_run_migrations(connection: Connection) -> None:
    context.configure(connection=connection, target_metadata=target_metadata, compare_type=True)
    with context.begin_transaction():
        context.run_migrations()


async def run_migrations_online() -> None:
    engine = create_async_engine(_database_url())
    async with engine.connect() as connection:
        await connection.run_sync(_do_run_migrations)
    await engine.dispose()


if context.is_offline_mode():
    run_migrations_offline()
else:
    asyncio.run(run_migrations_online())
