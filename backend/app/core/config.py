"""Central, environment-driven configuration."""

from functools import lru_cache
from typing import Literal

from pydantic import SecretStr, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

_PLACEHOLDER_MARKERS = ("change-me", "changeme", "placeholder")


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=(".env", "../.env"),
        env_file_encoding="utf-8",
        extra="ignore",
    )

    app_env: Literal["development", "test", "staging", "production"] = "development"
    app_name: str = "Lumora Elite Fitness & Lifestyle API"
    log_level: str = "INFO"

    secret_key: SecretStr = SecretStr("change-me-development-only")
    database_url: SecretStr = SecretStr(
        "postgresql+asyncpg://lumora_app:change-me@localhost:5432/lumora_dev"
    )
    # Schema-owner URL used only by Alembic (never by the running app). Falls back to
    # DATABASE_URL, which for the least-privilege runtime role cannot run DDL by design.
    migrations_database_url: SecretStr | None = None
    db_pool_size: int = 5
    db_max_overflow: int = 5

    # Lead capture / anti-spam (DB-backed limits, ADR-007).
    booking_limit_per_ip_hour: int = 5
    booking_limit_per_email_hour: int = 3
    booking_min_fill_seconds: int = 3
    booking_duplicate_window_minutes: int = 10
    contact_limit_per_ip_hour: int = 5
    contact_limit_per_email_hour: int = 3
    # Bump whenever the consent wording on the booking form changes.
    consent_text_version: str = "2026-12-v1"

    # Passwordless email OTP (FR-AUTH-02).
    otp_ttl_seconds: int = 600
    otp_max_attempts: int = 5
    otp_resend_cooldown_seconds: int = 60
    otp_limit_per_email_15min: int = 3
    otp_limit_per_ip_hour: int = 10

    # Server-side sessions (ADR-005).
    session_cookie_name: str = "lumora_session"
    csrf_cookie_name: str = "lumora_csrf"
    session_ttl_customer_hours: int = 168
    session_ttl_staff_hours: int = 12
    cookie_secure: bool = True  # browsers accept Secure cookies on http://localhost

    # Transactional email (OTP codes, request confirmations). Never marketing.
    email_backend: Literal["console", "smtp", "memory"] = "console"
    email_from: str = "Lumora <no-reply@example.com>"
    smtp_host: str = "localhost"
    smtp_port: int = 587
    smtp_username: str = ""
    smtp_password: SecretStr = SecretStr("")
    smtp_use_tls: bool = True
    smtp_timeout_seconds: int = 15

    # Comma-separated list of allowed browser origins.
    cors_allowed_origins: str = "http://localhost:5173"
    api_docs_enabled: bool = True

    @property
    def cors_origins(self) -> list[str]:
        return [o.strip() for o in self.cors_allowed_origins.split(",") if o.strip()]

    @property
    def is_production(self) -> bool:
        return self.app_env == "production"

    @model_validator(mode="after")
    def _refuse_insecure_production(self) -> "Settings":
        if self.app_env in ("production", "staging"):
            for name in ("secret_key", "database_url"):
                value = getattr(self, name).get_secret_value().lower()
                if any(marker in value for marker in _PLACEHOLDER_MARKERS):
                    raise ValueError(f"{name} must be set to a real value in {self.app_env}")
            if len(self.secret_key.get_secret_value()) < 32:
                raise ValueError("secret_key must be at least 32 characters")
            if "*" in self.cors_origins:
                raise ValueError("Wildcard CORS origin is not allowed")
            if self.email_backend != "smtp":
                # The console backend writes message bodies (incl. OTP codes) to logs.
                raise ValueError(f"email_backend must be 'smtp' in {self.app_env}")
            if self.smtp_use_tls is False:
                raise ValueError("SMTP without TLS is not allowed outside development")
        return self


@lru_cache
def get_settings() -> Settings:
    return Settings()
