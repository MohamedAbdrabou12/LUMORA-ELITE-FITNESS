import os
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from pathlib import Path

import pytest
from httpx import ASGITransport, AsyncClient


def _load_test_urls_from_dotenv() -> None:
    """Pick up TEST_* URLs from backend/.env (written by scripts/setup-local-db.ps1).
    Only TEST_* keys are read, so tests can never touch the development database."""
    env_file = Path(__file__).resolve().parents[2] / ".env"
    if not env_file.is_file():
        return
    for line in env_file.read_text(encoding="utf-8").splitlines():
        key, sep, value = line.partition("=")
        if sep and key.strip().startswith("TEST_"):
            os.environ.setdefault(key.strip(), value.strip())


_load_test_urls_from_dotenv()
os.environ["APP_ENV"] = "test"
os.environ["EMAIL_BACKEND"] = "memory"  # tests read OTP codes from the in-memory outbox
if test_db := os.environ.get("TEST_DATABASE_URL"):
    os.environ["DATABASE_URL"] = test_db
else:
    os.environ["DATABASE_URL"] = "postgresql+asyncpg://nobody:nothing@127.0.0.1:1/none"

from app.core.config import get_settings  # noqa: E402  (env must be set first)
from app.main import create_app  # noqa: E402

HAS_TEST_DB = bool(os.environ.get("TEST_DATABASE_URL"))
requires_db = pytest.mark.skipif(not HAS_TEST_DB, reason="TEST_DATABASE_URL not set")


@asynccontextmanager
async def make_client(ip: str = "127.0.0.1") -> AsyncIterator[AsyncClient]:
    """App client whose requests appear to come from `ip` (for per-IP rate-limit tests)."""
    get_settings.cache_clear()
    app = create_app()
    async with app.router.lifespan_context(app):
        transport = ASGITransport(app=app, client=(ip, 50000))
        async with AsyncClient(transport=transport, base_url="https://test") as ac:
            yield ac


@pytest.fixture
async def client() -> AsyncIterator[AsyncClient]:
    async with make_client() as ac:
        yield ac
