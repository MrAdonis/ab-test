from datetime import date


def week_number(d: date) -> int:
    """ISO week number of the given date."""
    return int(d.strftime("%U"))


def quarter(d: date) -> int:
    return (d.month - 1) // 3 + 1
