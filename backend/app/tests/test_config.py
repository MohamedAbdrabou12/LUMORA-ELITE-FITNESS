import pytest
from pydantic import SecretStr, ValidationError

from app.core.config import Settings
from app.core.logging import redact


def test_production_rejects_placeholder_secrets() -> None:
    with pytest.raises(ValidationError, match="secret_key"):
        Settings(app_env="production", secret_key=SecretStr("change-me"))


def test_production_rejects_short_secret() -> None:
    with pytest.raises(ValidationError, match="32 characters"):
        Settings(
            app_env="production",
            secret_key=SecretStr("x" * 10),
            database_url=SecretStr("postgresql+asyncpg://u:realpw@db/x"),
        )


def test_production_accepts_real_values() -> None:
    settings = Settings(
        app_env="production",
        secret_key=SecretStr("k" * 48),
        database_url=SecretStr("postgresql+asyncpg://u:realpw@db/x"),
        cors_allowed_origins="https://lumora.example",
        email_backend="smtp",
    )
    assert settings.cors_origins == ["https://lumora.example"]


def test_cors_origins_parsed_from_comma_list() -> None:
    settings = Settings(cors_allowed_origins="http://a.test, http://b.test ,")
    assert settings.cors_origins == ["http://a.test", "http://b.test"]


def test_log_redaction_masks_secrets_and_pii() -> None:
    event = redact(
        None,
        "info",
        {"otp_code": "123456", "msg": "mail to jane@example.com tel +971 55 123 4567"},
    )
    assert event["otp_code"] == "[redacted]"
    assert "jane@example.com" not in event["msg"]
    assert "[email]" in event["msg"]
    assert "[phone]" in event["msg"]


def test_migrations_url_is_optional_and_secret() -> None:
    settings = Settings(migrations_database_url=SecretStr("postgresql+asyncpg://o:pw@h/db"))
    assert settings.migrations_database_url is not None
    assert "pw" not in repr(settings.migrations_database_url)  # never leaks in logs/reprs
