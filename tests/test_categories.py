import unittest
from datetime import date
from categories import categorize, explain
from statements import sample


class RuleTests(unittest.TestCase):
    def test_whole_word(self):
        self.assertEqual(categorize("Current account fee"), "Other")
        self.assertEqual(categorize("RENT"), "Rent")

    def test_punctuation(self):
        self.assertEqual(explain("upi-PIZZA_HUT"), ("Dining", "pizza hut"))

    def test_brand_before_transfer(self):
        self.assertEqual(categorize("UPI / ZOMATO"), "Dining")

    def test_six_months(self):
        tx = sample(date(2026, 3, 1))
        self.assertEqual(tx.Date.dt.to_period("M").nunique(), 6)
        self.assertTrue((tx.Date.dt.date <= date(2026, 3, 1)).all())
