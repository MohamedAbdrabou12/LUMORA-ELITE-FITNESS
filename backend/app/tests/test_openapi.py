"""OpenAPI document quality (#15). No database needed: the schema is generated from code."""

from typing import Any

import pytest
from httpx import AsyncClient
from pydantic import BaseModel, ValidationError

from app.modules.admin.schemas import LeadStatusUpdate, NoteCreate
from app.modules.auth.schemas import OtpRequest, OtpVerify
from app.modules.bookings.schemas import BookingCreate
from app.modules.customers.schemas import ConsentPreferences, ProfileUpdate

MUTATIONS = {"post", "put", "patch", "delete"}
HTTP_METHODS = MUTATIONS | {"get", "head", "options"}
EXAMPLE_MODELS: list[type[BaseModel]] = [
    BookingCreate,
    OtpRequest,
    OtpVerify,
    ProfileUpdate,
    ConsentPreferences,
    LeadStatusUpdate,
    NoteCreate,
]


@pytest.fixture
async def spec(client: AsyncClient) -> dict[str, Any]:
    r = await client.get("/api/v1/openapi.json")
    assert r.status_code == 200
    return dict(r.json())


def operations(spec: dict[str, Any]) -> list[tuple[str, str, dict[str, Any]]]:
    return [
        (path, method, op)
        for path, item in spec["paths"].items()
        for method, op in item.items()
        if method in HTTP_METHODS
    ]


def test_document_structure(spec: dict[str, Any]) -> None:
    assert {"openapi", "info", "paths", "components"} <= spec.keys()
    assert spec["openapi"].startswith("3.")
    description = spec["info"]["description"]
    for topic in ("/api/v1", "X-CSRF-Token", '"data"', '"error"'):
        assert topic in description
    tags = {t["name"]: t for t in spec["tags"]}
    used = {tag for _, _, op in operations(spec) for tag in op.get("tags", [])}
    assert used <= tags.keys()
    assert all(t["description"] for t in tags.values())


def test_every_operation_has_summary_and_description(spec: dict[str, Any]) -> None:
    ops = operations(spec)
    assert len(ops) >= 20
    missing = [f"{m.upper()} {p}" for p, m, op in ops if not op.get("summary")]
    assert missing == []
    undescribed = [f"{m.upper()} {p}" for p, m, op in ops if not op.get("description")]
    assert undescribed == []


def test_mutations_with_input_document_422(spec: dict[str, Any]) -> None:
    """Every mutation that takes a body or parameters documents 422 with the error envelope.
    (POST /auth/logout takes no input, so FastAPI cannot return 422 for it.)"""
    checked = 0
    for path, method, op in operations(spec):
        if method not in MUTATIONS:
            continue
        if "requestBody" not in op and not op.get("parameters"):
            assert path == "/api/v1/auth/logout"
            continue
        checked += 1
        assert "422" in op["responses"], f"{method.upper()} {path}"
        schema = op["responses"]["422"]["content"]["application/json"]["schema"]
        assert schema == {"$ref": "#/components/schemas/ErrorEnvelope"}, f"{method} {path}"
    assert checked >= 8


def test_protected_routes_document_auth_errors(spec: dict[str, Any]) -> None:
    for path, method, op in operations(spec):
        if path.startswith("/api/v1/admin"):
            assert {"401", "403"} <= op["responses"].keys(), f"{method.upper()} {path}"
        if path.startswith("/api/v1/me") or path == "/api/v1/auth/session":
            assert "401" in op["responses"], f"{method.upper()} {path}"


def test_error_envelope_component(spec: dict[str, Any]) -> None:
    schemas = spec["components"]["schemas"]
    assert set(schemas["ErrorEnvelope"]["properties"]) == {"error", "meta"}
    assert set(schemas["ErrorBody"]["properties"]) == {"code", "message", "details"}
    # The default FastAPI 422 schema is fully replaced by the real envelope.
    assert "HTTPValidationError" not in schemas


@pytest.mark.parametrize("model", EXAMPLE_MODELS, ids=lambda m: m.__name__)
def test_examples_are_valid_and_fake(model: type[BaseModel]) -> None:
    examples = model.model_json_schema()["examples"]
    assert examples
    for example in examples:
        model.model_validate(example)  # examples must be accepted by the real validators
        text = str(example)
        if "@" in text:
            assert "@example.com" in text
        if "package" in text:
            assert any(code in text for code in ("silver", "gold", "platinum"))


@pytest.mark.parametrize("model", EXAMPLE_MODELS, ids=lambda m: m.__name__)
def test_examples_did_not_relax_validation(model: type[BaseModel]) -> None:
    example = dict(model.model_json_schema()["examples"][0])
    with pytest.raises(ValidationError):
        model.model_validate({**example, "unexpected_field": "x"})
