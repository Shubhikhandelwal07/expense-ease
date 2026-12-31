import unittest
import pandas as pd
from merchant_model import classify, suggest, examples, clean
from statements import normalise


class MerchantTests(unittest.TestCase):
    def test_payment_noise(self):
        self.assertEqual(classify("UPI / DOMINOS / INDORE 10020").category, "Dining")

    def test_uncertain(self):
        for x in ["", "UPI 123456", "UPI RAMESH", "??"]:
            self.assertEqual(suggest(x).category, "Other")

    def test_sets(self):
        train, test = [{clean(m) for m, _ in examples(part)} for part in ["train", "test"]]
        self.assertEqual((len(train), len(test)), (60, 30))
        self.assertFalse(train & test)

    def test_import(self):
        df = pd.DataFrame(
            dict(
                Date=["2026-01-01"] * 3,
                Description=["Dominos", "Dominos", "Salary"],
                Debit=[220, 0, 0],
                Credit=[0, 220, 1000],
            )
        )
        self.assertEqual(normalise(df).Category.tolist(), ["Dining", "Other", "Income"])

    def test_fallback(self):
        self.assertEqual(suggest("gas").method, "Keyword")
