import unittest
from datetime import date
from statements import sample
from insights_engine import forecast, review, demo_rows
import pandas as pd


class InsightsTests(unittest.TestCase):
    def setUp(self):
        self.tx = sample(date(2026, 12, 31))

    def test_no_leak(self):
        old = forecast(self.tx)[0]
        self.tx.loc[self.tx.Date >= old.index[-1], "Debit"] += 500
        new = forecast(self.tx)[0]
        pd.testing.assert_frame_equal(old.iloc[:, 1:], new.iloc[:, 1:])
        self.assertNotEqual(old.Actual.iloc[-1], new.Actual.iloc[-1])

    def test_gap(self):
        self.assertIsNone(forecast(self.tx[self.tx.Date.dt.month != 11]))

    def test_preview(self):
        earlier = self.tx.copy()
        d = review(demo_rows(self.tx))
        self.assertTrue(d.Reason.str.contains("Same merchant").any())
        self.assertIn("Unusual combination", d.iloc[-1].Reason)
        pd.testing.assert_frame_equal(self.tx, earlier)

    def test_short(self):
        self.assertTrue(review(self.tx.head(4)).Score.isna().all())
        self.assertIsNone(forecast(self.tx.head(4)))

    def test_no_debits(self):
        self.assertTrue(review(self.tx[self.tx.Credit > 0]).empty)

    def test_constant(self):
        days = pd.date_range("2026-01-01", periods=120)
        h, e, v, start = forecast(pd.DataFrame(dict(Date=days, Debit=10)))
        self.assertTrue((e == 0).all())
        self.assertEqual(list(v.values()), [70] * 3)
