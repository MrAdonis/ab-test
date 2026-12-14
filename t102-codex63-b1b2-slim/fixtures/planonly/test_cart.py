from cart import Cart
from pricing import calc_total


def test_calc_total_basic():
    assert calc_total([(10, 2), (5, 1)]) == 27.0


def test_calc_total_empty():
    assert calc_total([]) == 0


def test_cart_total():
    c = Cart()
    c.add(10, 2)
    c.add(5)
    assert c.total() == 27.0
    assert c.summary() == "2 items, total 27.00"
