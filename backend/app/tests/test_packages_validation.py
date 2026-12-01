from httpx import AsyncClient


async def test_invalid_package_code_is_rejected_before_database(client: AsyncClient) -> None:
    response = await client.get("/api/v1/packages/DROP TABLE")
    assert response.status_code == 422
    assert response.json()["error"]["code"] == "VALIDATION_ERROR"
