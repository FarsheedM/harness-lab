from pricing import total_price


def test_single_item():
    assert total_price([{"price": 10.0, "qty": 1}]) == 10.0
