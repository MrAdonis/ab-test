from pricing import calc_total


class Cart:
    def __init__(self):
        self.items = []

    def add(self, price, qty=1):
        self.items.append((price, qty))

    def total(self):
        return calc_total(self.items)

    def summary(self):
        return f"{len(self.items)} items, total {calc_total(self.items):.2f}"
