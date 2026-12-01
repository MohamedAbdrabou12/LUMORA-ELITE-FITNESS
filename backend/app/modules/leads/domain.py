"""Lead lifecycle rules (docs/API_DESIGN.md). Pure Python, no I/O, so it's easy to test."""

import enum


class LeadStatus(enum.StrEnum):
    NEW = "NEW"
    CONTACTED = "CONTACTED"
    INTERESTED = "INTERESTED"
    BOOKING_REQUESTED = "BOOKING_REQUESTED"
    CONVERTED = "CONVERTED"
    LOST = "LOST"


EMIRATES = (
    "dubai",
    "abu_dhabi",
    "sharjah",
    "ajman",
    "ras_al_khaimah",
    "fujairah",
    "umm_al_quwain",
)

_FORWARD: dict[LeadStatus, frozenset[LeadStatus]] = {
    LeadStatus.NEW: frozenset({LeadStatus.CONTACTED}),
    LeadStatus.CONTACTED: frozenset({LeadStatus.INTERESTED}),
    LeadStatus.INTERESTED: frozenset({LeadStatus.BOOKING_REQUESTED}),
    LeadStatus.BOOKING_REQUESTED: frozenset({LeadStatus.CONVERTED}),
    LeadStatus.CONVERTED: frozenset(),
    LeadStatus.LOST: frozenset(),
}
# Any open (non-terminal) lead can be marked LOST.
_OPEN = frozenset(
    {
        LeadStatus.NEW,
        LeadStatus.CONTACTED,
        LeadStatus.INTERESTED,
        LeadStatus.BOOKING_REQUESTED,
    }
)
# A lead already in conversation who submits a booking moves to BOOKING_REQUESTED.
# NEW leads stay NEW: nobody has contacted them yet (ADR-016).
AUTO_BOOKING_REQUESTED_FROM = frozenset({LeadStatus.CONTACTED, LeadStatus.INTERESTED})


class InvalidTransitionError(ValueError):
    pass


def allowed_transitions(current: LeadStatus, *, is_admin: bool) -> frozenset[LeadStatus]:
    allowed = set(_FORWARD[current])
    if current in _OPEN:
        allowed.add(LeadStatus.LOST)
    if current is LeadStatus.LOST and is_admin:
        allowed.add(LeadStatus.CONTACTED)  # re-engagement is admin-only
    return frozenset(allowed)


def ensure_transition(current: LeadStatus, new: LeadStatus, *, is_admin: bool) -> None:
    if new not in allowed_transitions(current, is_admin=is_admin):
        raise InvalidTransitionError(f"Cannot change lead status from {current} to {new}.")
