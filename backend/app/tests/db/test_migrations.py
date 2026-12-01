import asyncio
from typing import Any

from alembic import command
from alembic.autogenerate import compare_metadata
from alembic.migration import MigrationContext
from sqlalchemy import Connection, text
from sqlalchemy.ext.asyncio import create_async_engine

from app.db.models import Base
from app.tests.db.conftest import OWNER_URL, alembic_config, pytestmark  # noqa: F401


def _diff_against_models() -> list[Any]:
    def compare(sync_conn: Connection) -> list[Any]:
        ctx = MigrationContext.configure(sync_conn, opts={"compare_type": True})
        return list(compare_metadata(ctx, Base.metadata))

    async def run() -> list[Any]:
        engine = create_async_engine(OWNER_URL)
        async with engine.connect() as conn:
            diff = await conn.run_sync(compare)
        await engine.dispose()
        return diff

    return asyncio.run(run())


def _table_count() -> int:
    async def run() -> int:
        engine = create_async_engine(OWNER_URL)
        async with engine.connect() as conn:
            count = await conn.scalar(
                text(
                    "SELECT count(*) FROM information_schema.tables "
                    "WHERE table_schema = current_schema() AND table_name <> 'alembic_version'"
                )
            )
        await engine.dispose()
        return int(count or 0)

    return asyncio.run(run())


def test_migrations_round_trip_and_match_models(migrated_db: None) -> None:
    cfg = alembic_config()
    command.downgrade(cfg, "base")
    assert _table_count() == 0
    command.upgrade(cfg, "head")
    assert _table_count() == len(Base.metadata.tables)
    diff = _diff_against_models()
    assert diff == [], f"Models and migrations differ: {diff}"
