def cents_to_yuan(cents):
    """整数分转成两位小数的元字符串。"""
    sign = "-" if cents < 0 else ""
    cents = abs(cents)
    return f"{sign}{cents // 100}.{cents % 100:02d}"
