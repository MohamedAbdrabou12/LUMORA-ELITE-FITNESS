"""Packages API against the migrated, seeded test database (least-privilege role)."""

from httpx import AsyncClient

from app.tests.db.conftest import pytestmark  # noqa: F401


async def test_list_packages_matches_brochure(client: AsyncClient, migrated_db: None) -> None:
    response = await client.get("/api/v1/packages")
    assert response.status_code == 200
    assert response.headers["Cache-Control"] == "public, max-age=300"

    data = response.json()["data"]
    assert [p["code"] for p in data] == ["silver", "gold", "platinum"]
    summary = {
        p["code"]: (
            p["sessions"],
            p["validity_days"],
            p["price"]["formatted"],
            p["price_per_session"]["formatted"],
            p["is_most_popular"],
        )
        for p in data
    }
    assert summary == {
        "silver": (12, 60, "AED 2,028", "AED 169", False),
        "gold": (24, 120, "AED 3,600", "AED 150", True),
        "platinum": (24, 180, "AED 4,320", "AED 180", False),
    }


async def test_features_in_brochure_order_without_unverified_claims(
    client: AsyncClient, migrated_db: None
) -> None:
    data = (await client.get("/api/v1/packages")).json()["data"]
    by_code = {p["code"]: p["features"] for p in data}
    assert by_code["silver"][:2] == [
        "12 × 1-on-1 Personal Training Sessions",  # noqa: RUF001 (verbatim brochure text)
        "Training at Home / Residential Gym / Outdoor Location",
    ]
    assert by_code["platinum"][-1] == "Session Freeze Option"
    all_features = [f for features in by_code.values() for f in features]
    assert "Certified Personal Trainer" not in all_features
    assert len(by_code["silver"]) == 7  # 8 in brochure, 1 hidden pending verification
    assert len(by_code["gold"]) == 10  # 11 in brochure, 1 hidden
    assert len(by_code["platinum"]) == 12


async def test_get_single_package(client: AsyncClient, migrated_db: None) -> None:
    response = await client.get("/api/v1/packages/gold")
    assert response.status_code == 200
    body = response.json()
    assert body["data"]["name"] == "Gold"
    assert body["data"]["tier_label"] == "Transform"
    assert body["meta"]["request_id"]


async def test_unknown_package_returns_404_envelope(client: AsyncClient, migrated_db: None) -> None:
    response = await client.get("/api/v1/packages/diamond")
    assert response.status_code == 404
    assert response.json()["error"]["code"] == "NOT_FOUND"
