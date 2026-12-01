"""Phone normalization to E.164 (UAE default region)."""

import phonenumbers


def normalize_phone(raw: str, default_region: str = "AE") -> str:
    """Return the number in E.164 format or raise ValueError with a user-safe message."""
    try:
        parsed = phonenumbers.parse(raw, default_region)
    except phonenumbers.NumberParseException as exc:
        raise ValueError("Enter a valid phone number, including the country code.") from exc
    if not phonenumbers.is_valid_number(parsed):
        raise ValueError("Enter a valid phone number, including the country code.")
    return phonenumbers.format_number(parsed, phonenumbers.PhoneNumberFormat.E164)
