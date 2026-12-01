"""Read-only database diagnostics. Never prints credentials or personal data.

Usage (from backend/):  .venv\\Scripts\\python -m app.cli.db_check
"""

import asyncio
from typing import Any

from sqlalchemy import text
from sqlalchemy.engine import make_url
from sqlalchemy.ext.asyncio import create_async_engine

from app.core.config import get_settings

CHECKS: dict[str, str] = {
    "connected as": "SELECT current_user",
    "database": "SELECT current_database()",
    "server": "SELECT split_part(version(), ',', 1)",
    "search_path": "SHOW search_path",
    "current schema": "SELECT current_schema()",
    "superuser?": "SELECT rolsuper FROM pg_roles WHERE rolname = current_user",
    "can CREATE in schema?": "SELECT has_schema_privilege(current_schema(), 'CREATE')",
    "app tables": (
        "SELECT count(*) FROM information_schema.tables "
        "WHERE table_schema = current_schema() AND table_name <> 'alembic_version'"
    ),
}


# Only run when the table exists: PostgreSQL resolves table names at parse time.
TABLE_CHECKS: dict[str, tuple[str, str]] = {
    "alembic revision": (
        "alembic_version",
        "SELECT string_agg(version_num, ',') FROM alembic_version",
    ),
    "packages (active)": ("packages", "SELECT count(*) FROM packages WHERE is_active"),
    "roles": ("roles", "SELECT string_agg(name, ',' ORDER BY id) FROM roles"),
}


async def run(label: str, url: str) -> None:
    safe = make_url(url)
    print(f"\n== {label}: {safe.username}@{safe.host}:{safe.port}/{safe.database}")
    engine = create_async_engine(url)
    try:
        async with engine.connect() as conn:
            for name, sql in CHECKS.items():
                value: Any = await conn.scalar(text(sql))
                print(f"  {name:22s} {value}")
            for name, (table, sql) in TABLE_CHECKS.items():
                exists = await conn.scalar(text("SELECT to_regclass(:t) IS NOT NULL"), {"t": table})
                value = await conn.scalar(text(sql)) if exists else "not migrated"
                print(f"  {name:22s} {value}")
    except Exception as exc:  # report the failure type, never the URL or password
        print(f"  CONNECTION FAILED: {type(exc).__name__}")
    finally:
        await engine.dispose()


async def main() -> None:
    settings = get_settings()
    await run("runtime (DATABASE_URL)", settings.database_url.get_secret_value())
    if settings.migrations_database_url:
        await run(
            "migrations (MIGRATIONS_DATABASE_URL)",
            settings.migrations_database_url.get_secret_value(),
        )


if __name__ == "__main__":
    asyncio.run(main())
