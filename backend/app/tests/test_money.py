import pytest

from app.core.money import money


@pytest.mark.parametrize(
    ("minor", "expected"),
    [
        (202800, "AED 2,028"),
        (360000, "AED 3,600"),
        (432000, "AED 4,320"),
        (16900, "AED 169"),
        (12345, "AED 123.45"),
        (5, "AED 0.05"),
    ],
)
def test_money_formatting(minor: int, expected: str) -> None:
    value = money(minor, "AED")
    assert value.formatted == expected
    assert value.amount_minor == minor
    assert value.currency == "AED"
