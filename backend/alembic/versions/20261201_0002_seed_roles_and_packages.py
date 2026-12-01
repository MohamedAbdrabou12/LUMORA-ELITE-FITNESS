"""Seed roles and the official packages (verbatim from the brochure).

Revision ID: 0002_seed_roles_and_packages
Revises: 0001_initial_schema
Create Date: 2026-12-01

Source of truth: reference/Lumora_Luxury_Personal_Training_Brochure (1).pdf, transcribed in
docs/REQUIREMENTS.md#official-packages. Prices/features must not change without owner
approval; changes go through a new, reviewed migration (ADR-006).

Data is inlined (not imported from app code) so this migration stays frozen.
"""

import uuid
from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "0002_seed_roles_and_packages"
down_revision: str | None = "0001_initial_schema"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

_NS = uuid.UUID("6f1c2a4e-9a59-4d1e-8a8e-6a1d2b0c0001")  # deterministic seed IDs

ROLES = [
    (1, "customer", "Customer: own profile and booking requests only"),
    (2, "trainer", "Trainer: assigned leads only; notes and status updates"),
    (3, "admin", "Business owner/administrator: full access"),
]

# Claims awaiting verification (OQ-03) are stored verbatim but not public.
_UNVERIFIED = {"Certified Personal Trainer"}

PACKAGES = [
    {
        "code": "silver",
        "name": "Silver",
        "tier_label": "Starter",
        "sessions": 12,
        "validity_days": 60,
        "price_per_session_minor": 16900,  # AED 169
        "price_minor": 202800,  # AED 2,028
        "ideal_for": "Clients who want to start building a consistent fitness routine.",
        "is_most_popular": False,
        "display_order": 1,
        "features": [
            "12 × 1-on-1 Personal Training Sessions",
            "Training at Home / Residential Gym / Outdoor Location",
            "Certified Personal Trainer",
            "Initial Fitness Assessment",
            "Personalized Workout Plan",
            "Basic Mobility & Flexibility Guidance",
            "Lifestyle & Nutrition Guidance",
            "WhatsApp Trainer Support",
        ],
    },
    {
        "code": "gold",
        "name": "Gold",
        "tier_label": "Transform",
        "sessions": 24,
        "validity_days": 120,
        "price_per_session_minor": 15000,  # AED 150
        "price_minor": 360000,  # AED 3,600
        "ideal_for": "Clients committed to long-term progress and lifestyle change.",
        "is_most_popular": True,
        "display_order": 2,
        "features": [
            "24 × 1-on-1 Personal Training Sessions",
            "Training at Your Location",
            "Certified Personal Trainer",
            "Initial + Progress Fitness Assessment",
            "Personalized Training Program",
            "Strength + Mobility + Conditioning",
            "Lifestyle & Nutrition Guidance",
            "Progress Tracking",
            "Regular Trainer Check-ins",
            "WhatsApp Support",
            "Flexible Session Scheduling",
        ],
    },
    {
        "code": "platinum",
        "name": "Platinum",
        "tier_label": "Signature",
        "sessions": 24,
        "validity_days": 180,
        "price_per_session_minor": 18000,  # AED 180
        "price_minor": 432000,  # AED 4,320
        "ideal_for": "Clients looking for a more personalized, premium wellness experience.",
        "is_most_popular": False,
        "display_order": 3,
        "features": [
            "Premium 1-on-1 Personal Training",
            "Priority Trainer Selection",
            "Comprehensive Fitness Assessment",
            "Fully Customized Training Program",
            "Strength + Mobility + Conditioning",
            "Personalized Lifestyle Guidance",
            "Nutrition Guidance",
            "Detailed Progress Tracking",
            "Regular Progress Reviews",
            "Priority Support",
            "Flexible Scheduling",
            "Session Freeze Option",
        ],
    },
]

roles_t = sa.table(
    "roles",
    sa.column("id", sa.SmallInteger),
    sa.column("name", sa.String),
    sa.column("description", sa.Text),
)
packages_t = sa.table(
    "packages",
    sa.column("id", sa.Uuid),
    sa.column("code", sa.String),
    sa.column("name", sa.String),
    sa.column("tier_label", sa.String),
    sa.column("sessions", sa.SmallInteger),
    sa.column("validity_days", sa.SmallInteger),
    sa.column("price_minor", sa.Integer),
    sa.column("price_per_session_minor", sa.Integer),
    sa.column("currency", sa.String),
    sa.column("ideal_for", sa.Text),
    sa.column("is_most_popular", sa.Boolean),
    sa.column("is_active", sa.Boolean),
    sa.column("display_order", sa.SmallInteger),
)
features_t = sa.table(
    "package_features",
    sa.column("id", sa.Uuid),
    sa.column("package_id", sa.Uuid),
    sa.column("position", sa.SmallInteger),
    sa.column("label", sa.String),
    sa.column("is_public", sa.Boolean),
)


def upgrade() -> None:
    op.bulk_insert(roles_t, [{"id": i, "name": n, "description": d} for i, n, d in ROLES])

    package_rows, feature_rows = [], []
    for pkg in PACKAGES:
        pkg_id = uuid.uuid5(_NS, f"package:{pkg['code']}")
        package_rows.append(
            {
                "id": pkg_id,
                **{k: v for k, v in pkg.items() if k != "features"},
                "currency": "AED",
                "is_active": True,
            }
        )
        for position, label in enumerate(pkg["features"], start=1):
            feature_rows.append(
                {
                    "id": uuid.uuid5(_NS, f"feature:{pkg['code']}:{position}"),
                    "package_id": pkg_id,
                    "position": position,
                    "label": label,
                    "is_public": label not in _UNVERIFIED,
                }
            )
    op.bulk_insert(packages_t, package_rows)
    op.bulk_insert(features_t, feature_rows)


def downgrade() -> None:
    codes = [p["code"] for p in PACKAGES]
    pkg_ids = [uuid.uuid5(_NS, f"package:{c}") for c in codes]
    op.execute(features_t.delete().where(features_t.c.package_id.in_(pkg_ids)))
    op.execute(packages_t.delete().where(packages_t.c.code.in_(codes)))
    op.execute(roles_t.delete().where(roles_t.c.id.in_([r[0] for r in ROLES])))
