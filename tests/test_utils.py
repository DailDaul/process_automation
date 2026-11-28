import pytest
from app.utils import money


@pytest.mark.parametrize("cents, expected", [
    (0, "0,00 ₽"),
    (100, "1,00 ₽"),
    (149900, "1 499,00 ₽"),
    (None, "0,00 ₽"),
])
def test_money_formatting(cents, expected):
    assert money(cents) == expected