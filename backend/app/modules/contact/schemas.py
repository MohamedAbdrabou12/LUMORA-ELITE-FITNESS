"""Contact form input/output contracts."""

from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator

from app.core.phone import normalize_phone
from app.modules.bookings.schemas import Attribution, MarketingConsentIn, Strict
from app.modules.contact.models import MESSAGE_MAX_LENGTH, MESSAGE_MIN_LENGTH


class ContactCreate(Strict):
    model_config = ConfigDict(
        json_schema_extra={
            "examples": [
                {
                    "full_name": "Sara Example",
                    "email": "sara@example.com",
                    "phone": "+971 50 000 0000",
                    "message": "Do you train clients in Al Reem Island on weekends?",
                    "marketing_consent": {"email": False, "whatsapp": False, "phone": False},
                }
            ]
        }
    )

    full_name: str = Field(min_length=2, max_length=120)
    email: EmailStr = Field(max_length=254)
    phone: str = Field(min_length=6, max_length=32)
    message: str = Field(min_length=MESSAGE_MIN_LENGTH, max_length=MESSAGE_MAX_LENGTH)
    marketing_consent: MarketingConsentIn = Field(default_factory=MarketingConsentIn)
    attribution: Attribution = Field(default_factory=Attribution)
    # Anti-spam: hidden field humans leave empty, and when the form was opened (ms epoch).
    website: str = Field(default="", max_length=200)
    form_started_at: int | None = Field(default=None, ge=0)

    @field_validator("phone")
    @classmethod
    def _phone_e164(cls, value: str) -> str:
        return normalize_phone(value)

    @field_validator("full_name")
    @classmethod
    def _name_has_letters(cls, value: str) -> str:
        if not any(ch.isalpha() for ch in value):
            raise ValueError("Enter your full name.")
        return " ".join(value.split())


class ContactReceived(BaseModel):
    received: bool = True
    message: str = "Thank you. Your message has been received. Our team will get back to you."
