from datetime import date
from io import BytesIO
import unittest
import pandas as pd
import pdfplumber
from report import render_report, amount
from statements import sample
from scenarios import Case


def example(case=None):
    tx = sample(date(2026, 12, 31))
    end = tx.Date.max()
    start = end - pd.Timedelta(days=29)
    return render_report(
        tx[tx.Date >= start], start, end, 40000 + tx.Credit.sum() - tx.Debit.sum(), case, True
    )


def read(blob):
    with pdfplumber.open(BytesIO(blob)) as f:
        assert len(f.pages) == 1
        return f.pages[0].extract_text()


class ReportTests(unittest.TestCase):
    def test_tax_off(self):
        t = read(example())
        self.assertIn("No annual estimate included", t)
        self.assertNotIn("BLINKIT", t)
        self.assertIn("50,172", t)

    def test_tax_on(self):
        t = read(example(Case(salary=1300000, withheld=20000)))
        self.assertIn("26,000", t)
        self.assertIn("6,000", t)

    def test_income_only(self):
        df = sample(date(2026, 12, 31))
        t = read(render_report(df[df.Credit > 0], df.Date.min(), df.Date.max(), 200))
        self.assertIn("No outgoing transactions", t)

    def test_grouping(self):
        self.assertEqual(amount(-12345678), "-1,23,45,678")
