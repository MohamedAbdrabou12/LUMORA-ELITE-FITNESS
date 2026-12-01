"""Money is stored as integer minor units (ADR-009). Never use floats for prices."""

from pydantic import BaseModel


class Money(BaseModel):
    amount_minor: int
    currency: str
    formatted: str


def money(amount_minor: int, currency: str) -> Money:
    major, minor = divmod(amount_minor, 100)
    text = f"{currency} {major:,}" if minor == 0 else f"{currency} {major:,}.{minor:02d}"
    return Money(amount_minor=amount_minor, currency=currency, formatted=text)
