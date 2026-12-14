import re


def slugify(text):
    """Lowercase, replace whitespace with hyphens, drop other punctuation."""
    text = text.strip().lower()
    text = re.sub(r"\s", "-", text)
    return re.sub(r"[^a-z0-9\-]", "", text)


def word_count(text):
    return len(text.split())
