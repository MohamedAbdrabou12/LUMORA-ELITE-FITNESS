"""Booking request input/output contracts (docs/API_DESIGN.md)."""

from typing import Annotated, Literal

from pydantic import (
    BaseModel,
    ConfigDict,
    EmailStr,
    Field,
    StringConstraints,
    field_validator,
    model_validator,
)

from app.core.phone import normalize_phone
from app.modules.bookings.models import FITNESS_GOALS, LOCATION_TYPES
from app.modules.leads.domain import EMIRATES

Emirate = Literal[EMIRATES]  # type: ignore[valid-type]
FitnessGoal = Literal[FITNESS_GOALS]  # type: ignore[valid-type]
LocationType = Literal[LOCATION_TYPES]  # type: ignore[valid-type]
Day = Literal["mon", "tue", "wed", "thu", "fri", "sat", "sun"]
TimeWindow = Literal["early_morning", "morning", "afternoon", "evening"]

ShortText = Annotated[str, StringConstraints(strip_whitespace=True, max_length=200)]
UrlText = Annotated[str, StringConstraints(strip_whitespace=True, max_length=2048)]


class Strict(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)


class PreferredSchedule(Strict):
    days: list[Day] = Field(default_factory=list, max_length=7)
    time_windows: list[TimeWindow] = Field(default_factory=list, max_length=4)


class MarketingConsentIn(Strict):
    """Opt-in per channel. Defaults are OFF; nothing is pre-ticked."""

    email: bool = False
    whatsapp: bool = False
    phone: bool = False


class Attribution(Strict):
    utm_source: ShortText | None = None
    utm_medium: ShortText | None = None
    utm_campaign: ShortText | None = None
    utm_term: ShortText | None = None
    utm_content: ShortText | None = None
    referrer: UrlText | None = None
    landing_page: UrlText | None = None

    def utm(self) -> dict[str, str]:
        fields = ("utm_source", "utm_medium", "utm_campaign", "utm_term", "utm_content")
        return {f.removeprefix("utm_"): v for f in fields if (v := getattr(self, f))}


class BookingCreate(Strict):
    model_config = ConfigDict(
        json_schema_extra={
            "examples": [
                {
                    "full_name": "Sara Example",
                    "email": "sara@example.com",
                    "phone": "+971 50 000 0000",
                    "country": "AE",
                    "emirate": "dubai",
                    "area": "Dubai Marina",
                    "location_type": "home",
                    "fitness_goal": "strength",
                    "package_code": "gold",
                    "preferred_schedule": {"days": ["mon", "wed"], "time_windows": ["morning"]},
                    "notes": "Prefers early sessions.",
                    "marketing_consent": {"email": True, "whatsapp": False, "phone": False},
                    "attribution": {"utm_source": "instagram", "utm_campaign": "spring-launch"},
                }
            ]
        }
    )

    full_name: str = Field(min_length=2, max_length=120)
    email: EmailStr = Field(max_length=254)
    phone: str = Field(min_length=6, max_length=32)
    country: str = Field(default="AE", pattern=r"^[A-Z]{2}$")
    emirate: Emirate | None = None
    area: str | None = Field(default=None, max_length=120)
    location_type: LocationType = "undecided"
    fitness_goal: FitnessGoal
    package_code: str | None = Field(default=None, pattern=r"^[a-z0-9-]{1,32}$")
    preferred_schedule: PreferredSchedule = Field(default_factory=PreferredSchedule)
    notes: str | None = Field(default=None, max_length=1000)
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

    @model_validator(mode="after")
    def _emirate_required_in_uae(self) -> "BookingCreate":
        if self.country == "AE" and self.emirate is None:
            raise ValueError("Select your emirate.")
        return self


class BookingCreated(BaseModel):
    reference: str
    status: Literal["submitted"]
    message: str = (
        "Thank you. Your request has been received. Our team will contact you to confirm "
        "availability. Your booking is not confirmed until we contact you."
    )
