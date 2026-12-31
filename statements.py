"""Load uploaded statements or generate a synthetic ledger."""

import random
from datetime import date, timedelta
import pandas as pd
from categories import categorize
from merchant_model import suggest
from ledger import clean


def normalise(df):
    batch = clean(df, categorize)
    mapping = {
        name: suggest(name).category for name in batch.loc[batch.Debit > 0, "Merchant"].unique()
    }
    batch["Category"] = [
        mapping[m] if d > 0 else ("Income" if label == "Income" else "Other")
        for m, d, label in zip(batch.Merchant, batch.Debit, batch.Category)
    ]
    return batch


def read_upload(f):
    n = f.name.lower()
    if n.endswith(".csv"):
        return normalise(pd.read_csv(f))
    if n.endswith((".xlsx", ".xls")):
        return normalise(pd.read_excel(f))
    if n.endswith(".pdf"):
        try:
            import pdfplumber
        except ImportError:
            raise ValueError("PDF support needs: pip install pdfplumber")
        rows = []
        with pdfplumber.open(f) as pdf:
            for pg in pdf.pages:
                for t in pg.extract_tables():
                    rows += t
        if len(rows) < 2:
            raise ValueError("No table found (scanned PDFs need OCR).")
        return normalise(pd.DataFrame(rows[1:], columns=rows[0]))
    raise ValueError("Unsupported file type")


def sample(today=None):
    """~6 months of realistic household + freelance data ending today."""
    today = today or date.today()
    R = random.Random(7)
    rows = []
    first = today.replace(day=1)
    for k in range(5, -1, -1):
        m0 = (pd.Timestamp(first) - pd.DateOffset(months=k)).date()
        D = lambda d: m0 + timedelta(days=d - 1)
        rows += [
            (D(1), "SALARY ACME TECH", 0, 85000),
            (D(3), "NEFT RENT LANDLORD", 22000, 0),
            (D(7), "BESCOM ELECTRICITY", R.randint(1500, 2400), 0),
            (D(9), "SIP HDFC MUTUAL FUND", 10000, 0),
            (D(10), "JIO RECHARGE", 899, 0),
            (D(12), "CANVA ADOBE SUBSCRIPTION", 1200, 0),
            (D(R.randint(14, 26)), "FREELANCE INVOICE CLIENT", 0, R.randint(8000, 32000)),
            (D(20), "APOLLO PHARMACY", R.randint(300, 1800), 0),
        ]
        rows += [
            (
                D(R.randint(2, 28)),
                R.choice(["UPI BLINKIT", "UPI ZEPTO", "UPI BIGBASKET", "DMART"]),
                R.randint(700, 3200),
                0,
            )
            for _ in range(4)
        ]
        rows += [
            (D(R.randint(2, 28)), R.choice(["UPI ZOMATO", "UPI SWIGGY"]), R.randint(280, 950), 0)
            for _ in range(6)
        ]
        rows += [
            (
                D(R.randint(2, 28)),
                R.choice(["UBER TRIP", "OLA CABS", "IRCTC TICKET"]),
                R.randint(150, 1400),
                0,
            )
            for _ in range(4)
        ]
        rows += [
            (
                D(R.randint(2, 28)),
                R.choice(["AMAZON PAY", "MYNTRA", "FLIPKART"]),
                R.randint(500, 4500),
                0,
            )
            for _ in range(2)
        ]
        rows += [
            (D(15), "NETFLIX BOOKMYSHOW", R.randint(250, 900), 0),
            (D(R.randint(2, 28)), "UPI RAMESH K", R.randint(1000, 4000), 0),
        ]
    d = pd.DataFrame(rows, columns=["Date", "Merchant", "Debit", "Credit"])
    d["Date"] = pd.to_datetime(d.Date)
    d = d[d.Date.dt.date <= today]
    d["Category"] = d.Merchant.apply(categorize)
    d["Source"] = "Sample"
    return d
