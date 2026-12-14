TAX_RATE = 0.08


def calc_total(items):
    """items: list of (unit_price, quantity). Returns total with tax, rounded to cents."""
    subtotal = sum(price * qty for price, qty in items)
    return round(subtotal * (1 + TAX_RATE), 2)
