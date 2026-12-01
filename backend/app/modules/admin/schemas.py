import uuid
from datetime import UTC, datetime
from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

from app.modules.leads.domain import EMIRATES, LeadStatus

Emirate = Literal[EMIRATES]  # type: ignore[valid-type]
SortField = Literal["created_at", "-created_at", "status_changed_at", "-status_changed_at"]


class Strict(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)


class LeadFilters(Strict):
    q: str | None = Field(default=None, max_length=100)
    status: LeadStatus | None = None
    emirate: Emirate | None = None
    package: str | None = Field(default=None, pattern=r"^[a-z0-9-]{1,32}$")
    source: str | None = Field(default=None, max_length=64)
    created_from: datetime | None = None
    created_to: datetime | None = None
    assigned_trainer_id: uuid.UUID | None = None
    sort: SortField = "-created_at"
    page: int = Field(default=1, ge=1, le=10_000)
    page_size: int = Field(default=25, ge=1, le=100)


class TrainerRef(BaseModel):
    id: uuid.UUID
    display_name: str


class LeadSummary(BaseModel):
    id: uuid.UUID
    full_name: str
    email: str
    phone: str
    emirate: str | None
    area: str | None
    status: LeadStatus
    first_source: str | None
    assigned_trainer: TrainerRef | None
    latest_package: str | None
    bookings_count: int
    created_at: datetime
    status_changed_at: datetime | None


class BookingAdminView(BaseModel):
    id: uuid.UUID
    reference: str
    status: str
    package: str | None
    fitness_goal: str
    training_location_type: str
    preferred_schedule: dict[str, Any]
    notes: str | None
    utm: dict[str, Any]
    landing_page: str | None
    created_at: datetime


class ConsentView(BaseModel):
    channel: str
    granted: bool
    source: str
    consent_text_version: str
    created_at: datetime


class NoteView(BaseModel):
    id: uuid.UUID
    body: str
    author_name: str | None
    created_at: datetime


class ActivityView(BaseModel):
    action: str
    actor_name: str | None
    metadata: dict[str, Any]
    created_at: datetime


class LeadDetail(LeadSummary):
    country: str
    first_utm: dict[str, Any]
    first_referrer: str | None
    first_landing_page: str | None
    lost_reason: str | None
    converted_package: str | None
    current_consents: dict[str, bool]
    consent_history: list[ConsentView]
    bookings: list[BookingAdminView]
    notes: list[NoteView]
    activity: list[ActivityView]
    allowed_transitions: list[LeadStatus]


class LeadStatusUpdate(Strict):
    model_config = ConfigDict(
        json_schema_extra={
            "examples": [
                {"status": "CONTACTED"},
                {"status": "LOST", "lost_reason": "Chose another provider."},
                {"status": "CONVERTED", "converted_package": "gold"},
            ]
        }
    )

    status: LeadStatus
    lost_reason: str | None = Field(default=None, min_length=3, max_length=500)
    converted_package: str | None = Field(default=None, pattern=r"^[a-z0-9-]{1,32}$")

    @model_validator(mode="after")
    def _requirements(self) -> "LeadStatusUpdate":
        if self.status is LeadStatus.LOST and not self.lost_reason:
            raise ValueError("A reason is required when marking a lead as lost.")
        if self.status is LeadStatus.CONVERTED and not self.converted_package:
            raise ValueError("Select the package the client purchased.")
        return self


class AssignmentUpdate(Strict):
    trainer_id: uuid.UUID | None


class NoteCreate(Strict):
    model_config = ConfigDict(
        json_schema_extra={"examples": [{"body": "Called, prefers weekday mornings."}]}
    )

    body: str = Field(min_length=1, max_length=4000)


class Page[T](BaseModel):
    items: list[T]
    page: int
    page_size: int
    total: int


class AnalyticsFilters(Strict):
    """Optional lead/booking creation window: `created_from` inclusive, `created_to` exclusive."""

    created_from: datetime | None = None
    created_to: datetime | None = None

    @field_validator("created_from", "created_to")
    @classmethod
    def _assume_utc(cls, value: datetime | None) -> datetime | None:
        # Naive datetimes are read as UTC, so the two bounds are always comparable.
        return value.replace(tzinfo=UTC) if value and value.tzinfo is None else value

    @model_validator(mode="after")
    def _ordered(self) -> "AnalyticsFilters":
        if self.created_from and self.created_to and self.created_from > self.created_to:
            raise ValueError("created_from must not be after created_to.")
        return self


class RecentCounts(BaseModel):
    last_7_days: int
    last_30_days: int


class Overview(BaseModel):
    total_leads: int
    total_bookings: int
    leads_by_status: dict[LeadStatus, int]
    new_leads: RecentCounts
    new_bookings: RecentCounts


class PackageStats(BaseModel):
    package: str
    bookings: int
    converted_leads: int


class SegmentStats(BaseModel):
    key: str | None
    leads: int
    converted: int


class SourceAnalytics(BaseModel):
    by_source: list[SegmentStats]
    by_campaign: list[SegmentStats]
