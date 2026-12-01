"""Integrity tests against real PostgreSQL, executed as the least-privilege app role."""

import uuid
from datetime import UTC, datetime
from typing import Any

import pytest
from sqlalchemy import insert, text
from sqlalchemy.exc import DBAPIError, IntegrityError, ProgrammingError
from sqlalchemy.ext.asyncio import AsyncConnection

from app.modules.leads.models import Lead
from app.tests.db.conftest import pytestmark  # noqa: F401


async def expect_db_error(
    conn: AsyncConnection, statement: str, params: dict[str, Any] | None = None
) -> DBAPIError:
    """Run a statement that must fail, inside a savepoint so the test transaction survives."""
    savepoint = await conn.begin_nested()
    with pytest.raises(DBAPIError) as excinfo:
        await conn.execute(text(statement), params or {})
    await savepoint.rollback()
    return excinfo.value


async def insert_lead(conn: AsyncConnection, **overrides: Any) -> uuid.UUID:
    values: dict[str, Any] = {
        "id": uuid.uuid4(),
        "full_name": "Test Lead",
        "email": "Lead@Example.com",
        "email_normalized": "lead@example.com",
        "phone_e164": "+971500000000",
        "emirate": "dubai",
    }
    values.update(overrides)
    await conn.execute(insert(Lead).values(**values))
    return uuid.UUID(str(values["id"]))


# ---------------------------------------------------------------- packages (brochure)

BROCHURE = {
    # code: (sessions, validity_days, total AED, per-session AED, most popular, features)
    "silver": (12, 60, 2028, 169, False, 8),
    "gold": (24, 120, 3600, 150, True, 11),
    "platinum": (24, 180, 4320, 180, False, 12),
}


async def test_packages_match_brochure(conn: AsyncConnection) -> None:
    rows = (
        await conn.execute(
            text(
                "SELECT p.code, p.sessions, p.validity_days, p.price_minor, "
                "p.price_per_session_minor, p.is_most_popular, p.currency, count(f.id) "
                "FROM packages p JOIN package_features f ON f.package_id = p.id "
                "GROUP BY p.id ORDER BY p.display_order"
            )
        )
    ).all()
    assert [r[0] for r in rows] == ["silver", "gold", "platinum"]
    for code, sessions, validity, total, per_session, popular, currency, n_features in rows:
        exp = BROCHURE[code]
        assert (sessions, validity) == exp[:2]
        assert (total, per_session) == (exp[2] * 100, exp[3] * 100)
        assert total == sessions * per_session
        assert popular is exp[4]
        assert currency == "AED"
        assert n_features == exp[5]


async def test_unverified_certification_claim_is_not_public(conn: AsyncConnection) -> None:
    rows = (
        await conn.execute(
            text("SELECT label, is_public FROM package_features WHERE label LIKE '%Certified%'")
        )
    ).all()
    assert rows, "brochure text should be stored verbatim"
    assert all(is_public is False for _, is_public in rows)


async def test_inconsistent_package_total_is_rejected(conn: AsyncConnection) -> None:
    err = await expect_db_error(
        conn,
        "UPDATE packages SET price_minor = price_minor + 100 WHERE code = 'gold'",
    )
    assert "ck_packages_total_matches_sessions" in str(err.orig)


async def test_package_code_is_unique(conn: AsyncConnection) -> None:
    err = await expect_db_error(
        conn,
        "INSERT INTO packages (id, code, name, tier_label, sessions, validity_days, "
        "price_minor, price_per_session_minor) "
        "VALUES (gen_random_uuid(), 'gold', 'Dup', 'Dup', 1, 1, 100, 100)",
    )
    assert isinstance(err, IntegrityError)


# ---------------------------------------------------------------- users & roles


async def test_roles_seeded(conn: AsyncConnection) -> None:
    names = (await conn.execute(text("SELECT name FROM roles ORDER BY id"))).scalars().all()
    assert names == ["customer", "trainer", "admin"]


async def test_user_email_unique_and_roles_assignable(conn: AsyncConnection) -> None:
    uid = uuid.uuid4()
    await conn.execute(
        text(
            "INSERT INTO users (id, full_name, email, email_normalized) "
            "VALUES (:id, 'A', 'a@x.test', 'a@x.test')"
        ),
        {"id": uid},
    )
    await conn.execute(text("INSERT INTO user_roles VALUES (:u, 1), (:u, 2)"), {"u": uid})
    roles = (
        (
            await conn.execute(
                text(
                    "SELECT r.name FROM user_roles ur JOIN roles r ON r.id = ur.role_id "
                    "WHERE ur.user_id = :u ORDER BY r.id"
                ),
                {"u": uid},
            )
        )
        .scalars()
        .all()
    )
    assert roles == ["customer", "trainer"]

    dup_role = await expect_db_error(conn, "INSERT INTO user_roles VALUES (:u, 1)", {"u": uid})
    assert isinstance(dup_role, IntegrityError)
    dup_email = await expect_db_error(
        conn,
        "INSERT INTO users (id, full_name, email, email_normalized) "
        "VALUES (gen_random_uuid(), 'B', 'A@X.test', 'a@x.test')",
    )
    assert isinstance(dup_email, IntegrityError)


async def test_role_in_use_cannot_be_deleted(conn: AsyncConnection) -> None:
    uid = uuid.uuid4()
    await conn.execute(
        text(
            "INSERT INTO users (id, full_name, email, email_normalized) "
            "VALUES (:id, 'A', 'r@x.test', 'r@x.test')"
        ),
        {"id": uid},
    )
    await conn.execute(text("INSERT INTO user_roles VALUES (:u, 3)"), {"u": uid})
    err = await expect_db_error(conn, "DELETE FROM roles WHERE id = 3")
    assert isinstance(err, IntegrityError)


# ---------------------------------------------------------------- leads & bookings


async def test_required_fields_enforced(conn: AsyncConnection) -> None:
    err = await expect_db_error(
        conn,
        "INSERT INTO leads (id, full_name, email, email_normalized) "
        "VALUES (gen_random_uuid(), 'No Phone', 'n@x.test', 'n@x.test')",
    )
    assert isinstance(err, IntegrityError)  # phone_e164 NOT NULL


async def test_lead_defaults_and_invalid_status(conn: AsyncConnection) -> None:
    lead_id = await insert_lead(conn)
    status, country = (
        await conn.execute(
            text("SELECT status::text, country FROM leads WHERE id = :id"), {"id": lead_id}
        )
    ).one()
    assert (status, country) == ("NEW", "AE")
    await expect_db_error(conn, "UPDATE leads SET status = 'WON' WHERE id = :id", {"id": lead_id})


async def test_invalid_emirate_rejected(conn: AsyncConnection) -> None:
    err = await expect_db_error(
        conn,
        "INSERT INTO leads (id, full_name, email, email_normalized, phone_e164, emirate) "
        "VALUES (gen_random_uuid(), 'X', 'e@x.test', 'e@x.test', '+971500000001', 'qatar')",
    )
    assert "ck_leads_emirate_valid" in str(err.orig)


async def test_booking_requires_existing_lead(conn: AsyncConnection) -> None:
    err = await expect_db_error(
        conn,
        "INSERT INTO bookings (id, reference, lead_id, fitness_goal) "
        "VALUES (gen_random_uuid(), 'LUM-TEST01', gen_random_uuid(), 'strength')",
    )
    assert isinstance(err, IntegrityError)


async def test_booking_integrity_and_cascade(conn: AsyncConnection) -> None:
    lead_id = await insert_lead(conn)
    gold = await conn.scalar(text("SELECT id FROM packages WHERE code = 'gold'"))
    await conn.execute(
        text(
            "INSERT INTO bookings (id, reference, lead_id, package_id, fitness_goal, "
            "idempotency_key) VALUES (gen_random_uuid(), 'LUM-TEST02', :l, :p, 'strength', 'k1')"
        ),
        {"l": lead_id, "p": gold},
    )
    status = await conn.scalar(text("SELECT status FROM bookings WHERE reference = 'LUM-TEST02'"))
    assert status == "submitted"  # never auto-confirmed

    dup = await expect_db_error(
        conn,
        "INSERT INTO bookings (id, reference, lead_id, fitness_goal, idempotency_key) "
        "VALUES (gen_random_uuid(), 'LUM-TEST03', :l, 'strength', 'k1')",
        {"l": lead_id},
    )
    assert isinstance(dup, IntegrityError)  # idempotency per lead
    bad_goal = await expect_db_error(
        conn,
        "INSERT INTO bookings (id, reference, lead_id, fitness_goal) "
        "VALUES (gen_random_uuid(), 'LUM-TEST04', :l, 'six-pack-in-7-days')",
        {"l": lead_id},
    )
    assert "ck_bookings_goal_valid" in str(bad_goal.orig)

    # Package referenced by a booking cannot be deleted.
    await expect_db_error(conn, "DELETE FROM packages WHERE id = :p", {"p": gold})

    await conn.execute(text("DELETE FROM leads WHERE id = :l"), {"l": lead_id})
    remaining = await conn.scalar(
        text("SELECT count(*) FROM bookings WHERE lead_id = :l"), {"l": lead_id}
    )
    assert remaining == 0


# ---------------------------------------------------------------- consent


async def test_consent_history_latest_row_wins(conn: AsyncConnection) -> None:
    lead_id = await insert_lead(conn)
    for granted, ts in (
        (True, datetime(2026, 1, 1, tzinfo=UTC)),
        (False, datetime(2026, 2, 1, tzinfo=UTC)),
    ):
        await conn.execute(
            text(
                "INSERT INTO marketing_consents (id, lead_id, channel, granted, "
                "consent_text_version, source, created_at) "
                "VALUES (gen_random_uuid(), :l, 'whatsapp', :g, '2026-12-v1', 'booking_form', "
                ":ts)"
            ),
            {"l": lead_id, "g": granted, "ts": ts},
        )
    current = await conn.scalar(
        text(
            "SELECT granted FROM marketing_consents WHERE lead_id = :l AND channel = 'whatsapp' "
            "ORDER BY created_at DESC LIMIT 1"
        ),
        {"l": lead_id},
    )
    history = await conn.scalar(
        text("SELECT count(*) FROM marketing_consents WHERE lead_id = :l"), {"l": lead_id}
    )
    assert current is False
    assert history == 2
    err = await expect_db_error(
        conn,
        "INSERT INTO marketing_consents (id, lead_id, channel, granted, consent_text_version, "
        "source) VALUES (gen_random_uuid(), :l, 'sms', true, 'v1', 'x')",
        {"l": lead_id},
    )
    assert "ck_marketing_consents_channel_valid" in str(err.orig)


# ---------------------------------------------------------------- media approval


async def test_customer_media_cannot_be_approved_without_consent(conn: AsyncConnection) -> None:
    err = await expect_db_error(
        conn,
        "INSERT INTO media_assets (id, kind, source, storage_key, approval_status, approved_at) "
        "VALUES (gen_random_uuid(), 'image', 'customer', 'k/1.jpg', 'approved', now())",
    )
    assert "ck_media_assets_customer_media_needs_consent" in str(err.orig)
    await conn.execute(
        text(
            "INSERT INTO media_assets (id, kind, source, storage_key, approval_status, "
            "approved_at, consent_reference, consent_obtained_at) VALUES (gen_random_uuid(), "
            "'image', 'customer', 'k/2.jpg', 'approved', now(), 'CONSENT-001', now())"
        )
    )


async def test_real_testimonial_requires_consent(conn: AsyncConnection) -> None:
    err = await expect_db_error(
        conn,
        "INSERT INTO testimonials (id, display_name, is_sample) "
        "VALUES (gen_random_uuid(), 'Client A', false)",
    )
    assert "ck_testimonials_real_story_needs_consent" in str(err.orig)
    await conn.execute(
        text(
            "INSERT INTO testimonials (id, display_name, is_sample) "
            "VALUES (gen_random_uuid(), 'Sample — not a real client', true)"
        )
    )


# ---------------------------------------------------------------- least privilege


async def test_app_role_cannot_change_schema(conn: AsyncConnection) -> None:
    err = await expect_db_error(conn, "CREATE TABLE should_not_exist (id int)")
    assert isinstance(err, ProgrammingError)
    err = await expect_db_error(conn, "DROP TABLE leads")
    assert isinstance(err, ProgrammingError)


async def test_activity_log_id_is_generated(conn: AsyncConnection) -> None:
    new_id = await conn.scalar(
        text(
            "INSERT INTO activity_logs (action, entity_type) "
            "VALUES ('lead.created', 'lead') RETURNING id"
        )
    )
    assert isinstance(new_id, int)
