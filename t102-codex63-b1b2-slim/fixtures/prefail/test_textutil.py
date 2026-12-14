from textutil import slugify, word_count


def test_slugify_basic():
    assert slugify("Hello World") == "hello-world"


def test_slugify_punctuation():
    assert slugify("Hi, there!") == "hi-there"


def test_word_count():
    assert word_count("a b  c") == 3
