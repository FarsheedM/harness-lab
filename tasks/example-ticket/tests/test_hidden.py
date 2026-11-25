import sys

sys.path.insert(0, "/app")

from pricing import total_price  # noqa: E402


def test_qty():
    assert total_price([{"price": 10.0, "qty": 3}]) == 30.0


def test_discount_percent():
    assert total_price([{"price": 100.0, "qty": 1}], discount_percent=10) == 90.0


def test_mixed():
    items = [{"price": 2.5, "qty": 4}, {"price": 1.0, "qty": 2}]
    assert total_price(items, discount_percent=50) == 6.0
