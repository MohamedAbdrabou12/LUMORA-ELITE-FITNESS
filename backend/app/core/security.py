"""Small, dependency-free security helpers."""

import hashlib
import hmac

from app.core.config import get_settings


def keyed_hash(value: str, *, purpose: str) -> bytes:
    """HMAC-SHA256 of `value`, domain-separated by `purpose`. Used so raw IPs are never stored."""
    key = get_settings().secret_key.get_secret_value().encode()
    return hmac.new(key, f"{purpose}:{value}".encode(), hashlib.sha256).digest()


def normalize_email(email: str) -> str:
    return email.strip().lower()
