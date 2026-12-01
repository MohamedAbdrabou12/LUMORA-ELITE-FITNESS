"""Database test fixtures.

- Migrations run as the schema owner (TEST_MIGRATIONS_DATABASE_URL).
- Tests run as the least-privilege app role (TEST_DATABASE_URL), each inside a transaction
  that is rolled back, so tests never leave data behind.
"""

import argparse
import os
from collections.abc import AsyncIterator
from pathlib import Path

import pytest
from alembic import command
from alembic.config import Config
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncConnection, AsyncEngine, create_async_engine

BACKEND_DIR = Path(__file__).resolve().parents[3]
OWNER_URL = os.environ.get("TEST_MIGRATIONS_DATABASE_URL", "")
APP_URL = os.environ.get("TEST_DATABASE_URL", "")

pytestmark = pytest.mark.skipif(
    not (OWNER_URL and APP_URL),
    reason="TEST_DATABASE_URL and TEST_MIGRATIONS_DATABASE_URL not set",
)


def pytest_collection_modifyitems(items: list[pytest.Item]) -> None:
    """Run the migration round-trip first, on a pristine schema. Later API tests leave
    bookings that (correctly) block the seed downgrade's package deletion."""
    items.sort(key=lambda item: 0 if "test_migrations" in item.nodeid else 1)


def alembic_config() -> Config:
    cfg = Config(str(BACKEND_DIR / "alembic.ini"))
    cfg.set_main_option("script_location", str(BACKEND_DIR / "alembic"))
    cfg.cmd_opts = argparse.Namespace(x=[f"db_url={OWNER_URL}"])
    return cfg


@pytest.fixture(scope="session")
def migrated_db() -> None:
    if not (OWNER_URL and APP_URL):
        pytest.skip("test database not configured")
    command.upgrade(alembic_config(), "head")


@pytest.fixture(scope="session")
async def app_engine(migrated_db: None) -> AsyncIterator[AsyncEngine]:
    engine = create_async_engine(APP_URL)
    yield engine
    await engine.dispose()


TEST_EMAIL_DOMAIN = "example.com"
TEST_EMAIL_PREFIX = "lumora-test-"


@pytest.fixture(scope="session", autouse=True)
async def _cleanup_api_test_data() -> AsyncIterator[None]:
    """API tests commit real rows; remove everything created with test emails afterwards."""
    yield
    if not (OWNER_URL and APP_URL):
        return
    engine = create_async_engine(APP_URL)
    pattern = f"{TEST_EMAIL_PREFIX}%@{TEST_EMAIL_DOMAIN}"
    async with engine.begin() as connection:
        await connection.execute(
            text(
                "DELETE FROM activity_logs WHERE entity_id IN ("
                " SELECT id FROM leads WHERE email_normalized LIKE :p"
                " UNION SELECT b.id FROM bookings b JOIN leads l ON l.id = b.lead_id"
                "  WHERE l.email_normalized LIKE :p)"
            ),
            {"p": pattern},
        )
        await connection.execute(
            text(
                "DELETE FROM activity_logs WHERE entity_id IN "
                "(SELECT id FROM users WHERE email_normalized LIKE :p)"
            ),
            {"p": pattern},
        )
        await connection.execute(
            text("DELETE FROM otp_codes WHERE email_normalized LIKE :p"), {"p": pattern}
        )
        await connection.execute(
            text(
                "DELETE FROM trainers WHERE user_id IN "
                "(SELECT id FROM users WHERE email_normalized LIKE :p)"
            ),
            {"p": pattern},
        )
        # Cascades to user_sessions and user_roles; leads.user_id is SET NULL.
        await connection.execute(
            text("DELETE FROM users WHERE email_normalized LIKE :p"), {"p": pattern}
        )
        # Cascades to bookings, marketing_consents and admin_notes.
        await connection.execute(
            text("DELETE FROM leads WHERE email_normalized LIKE :p"), {"p": pattern}
        )
    await engine.dispose()


@pytest.fixture
async def conn(app_engine: AsyncEngine) -> AsyncIterator[AsyncConnection]:
    async with app_engine.connect() as connection:
        transaction = await connection.begin()
        try:
            yield connection
        finally:
            await transaction.rollback()
