import unittest

from app.money import cents_to_yuan


class MoneyTest(unittest.TestCase):
    def test_basic(self):
        self.assertEqual(cents_to_yuan(1205), "12.05")

    def test_negative(self):
        self.assertEqual(cents_to_yuan(-30), "-0.30")
