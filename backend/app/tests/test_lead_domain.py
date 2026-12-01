import pytest

from app.modules.leads.domain import (
    AUTO_BOOKING_REQUESTED_FROM,
    InvalidTransitionError,
    LeadStatus,
    allowed_transitions,
    ensure_transition,
)

S = LeadStatus


@pytest.mark.parametrize(
    ("current", "new"),
    [
        (S.NEW, S.CONTACTED),
        (S.CONTACTED, S.INTERESTED),
        (S.INTERESTED, S.BOOKING_REQUESTED),
        (S.BOOKING_REQUESTED, S.CONVERTED),
        (S.NEW, S.LOST),
        (S.CONTACTED, S.LOST),
        (S.INTERESTED, S.LOST),
        (S.BOOKING_REQUESTED, S.LOST),
    ],
)
def test_valid_transitions_for_staff(current: LeadStatus, new: LeadStatus) -> None:
    ensure_transition(current, new, is_admin=False)


@pytest.mark.parametrize(
    ("current", "new"),
    [
        (S.NEW, S.CONVERTED),  # cannot skip the pipeline
        (S.NEW, S.INTERESTED),
        (S.CONTACTED, S.NEW),  # no going backwards
        (S.CONVERTED, S.LOST),  # terminal
        (S.CONVERTED, S.CONTACTED),
        (S.NEW, S.NEW),  # no-op is not a transition
    ],
)
def test_invalid_transitions_rejected(current: LeadStatus, new: LeadStatus) -> None:
    with pytest.raises(InvalidTransitionError):
        ensure_transition(current, new, is_admin=True)


def test_lost_reengagement_is_admin_only() -> None:
    ensure_transition(S.LOST, S.CONTACTED, is_admin=True)
    with pytest.raises(InvalidTransitionError):
        ensure_transition(S.LOST, S.CONTACTED, is_admin=False)
    assert allowed_transitions(S.LOST, is_admin=False) == frozenset()


def test_converted_is_terminal() -> None:
    assert allowed_transitions(S.CONVERTED, is_admin=True) == frozenset()


def test_auto_booking_requested_sources() -> None:
    assert frozenset({S.CONTACTED, S.INTERESTED}) == AUTO_BOOKING_REQUESTED_FROM
    assert S.NEW not in AUTO_BOOKING_REQUESTED_FROM  # uncontacted leads stay NEW
