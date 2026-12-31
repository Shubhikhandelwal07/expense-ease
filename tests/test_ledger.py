import unittest
import pandas as pd
from ledger import clean, overlaps, backtest, predict


class LedgerTests(unittest.TestCase):
    def setUp(self):
        self.rows = pd.read_csv("demo.csv")
        self.load = lambda data: clean(data, lambda s: "Other")
        self.weeks = pd.DataFrame(
            {"Date": pd.date_range("2026-01-01", periods=20, freq="7D"), "Debit": range(20)}
        )

    def test_dates(self):
        self.assertEqual(self.load(self.rows).Date.iloc[0], pd.Timestamp("2026-01-03"))

    def test_duplicate_and_reimport(self):
        x = self.load(self.rows)
        self.assertEqual(sum(overlaps(x.iloc[:0], x)), 1)
        self.assertTrue(overlaps(x, x).all())

    def test_errors(self):
        self.rows.loc[0, "Debit"] = 1
        self.rows.loc[1, "Date"] = "bad"
        self.assertEqual(self.load(self.rows).attrs["invalid"], 2)

    def test_constant(self):
        self.assertEqual(predict([80] * 10), 80)

    def test_missing_week(self):
        self.assertIsNone(backtest(self.weeks.drop(8)))

    def test_old_gap(self):
        self.assertIsNotNone(backtest(self.weeks.drop(3)))

    def test_no_lookahead(self):
        a = backtest(self.weeks)[0]
        self.weeks.loc[18, "Debit"] = 500000
        b = backtest(self.weeks)[0]
        self.assertTrue(a.Ridge.equals(b.Ridge))
        self.assertFalse(a.Actual.equals(b.Actual))
