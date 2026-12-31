"""Statement cleaning and a time-ordered weekly forecasting experiment."""

import pandas as pd
import numpy as np


def clean(df, classify):
    df = df.reset_index(drop=True).copy()
    df.columns = [str(c).strip() for c in df.columns]

    def find(*names):
        return next((c for c in df if any(n in c.lower() for n in names)), None)

    dt, ds = find("date"), find("merchant", "narration", "description", "remarks", "particulars")
    de, cr = find("withdrawal", "debit"), find("deposit", "credit")
    if not df.columns.is_unique or not (dt and ds and (de or cr)):
        raise ValueError("Use unique columns for Date, Description, Debit and Credit.")

    def amount(col):
        if not col:
            return pd.Series(0.0, index=df.index)
        s = df[col].fillna("").astype(str).str.replace(r"[₹,\s]", "", regex=True)
        return pd.to_numeric(s.replace({"": "0", "-": "0"}), errors="coerce").round(2)

    def parse_date(v):
        if isinstance(v, (float, int)):
            return pd.NaT
        text = str(v).strip()
        return pd.to_datetime(text, dayfirst=not text[:4].isdigit(), errors="coerce")

    dates = pd.to_datetime(df[dt].map(parse_date), errors="coerce")
    if isinstance(dates.dtype, pd.DatetimeTZDtype):
        dates = dates.dt.tz_localize(None)
    out = pd.DataFrame(
        dict(
            Date=dates.dt.normalize(),
            Merchant=df[ds].fillna("").astype(str).str.strip(),
            Debit=amount(de),
            Credit=amount(cr),
        )
    )
    valid = (
        out.Date.notna()
        & out.Merchant.ne("")
        & np.isfinite(out.Debit + out.Credit)
        & out.Debit.ge(0)
        & out.Credit.ge(0)
        & (out.Debit.gt(0) ^ out.Credit.gt(0))
    )
    out = out.loc[valid].copy()
    out["Category"] = out.Merchant.map(classify)
    out["Source"] = "Statement"
    out.attrs["invalid"] = int((~valid).sum())
    return out


def overlaps(old, new):
    keys = ["Date", "Merchant", "Debit", "Credit"]

    def keyset(d):
        x = d[keys].copy()
        x["Merchant"] = x.Merchant.astype(str).str.casefold().str.strip()
        return pd.MultiIndex.from_frame(x)

    k = keyset(new)
    return k.duplicated() | k.isin(keyset(old))


def predict(y):
    """Ridge with two lagged weeks, expanding training scale and unpenalised bias."""
    z = np.asarray(y, dtype=float)
    mean = z.mean()
    scale = z.std() or 1.0
    u = (z - mean) / scale
    x = np.column_stack([np.ones(len(z) - 2), u[1:-1], u[:-2]])
    beta = np.linalg.solve(x.T @ x + np.diag([0.0, 1.0, 1.0]), x.T @ u[2:])
    return max(0.0, mean + scale * (beta @ [1.0, u[-1], u[-2]]))


def backtest(tx):
    if tx.empty:
        return None
    weeks = tx.groupby(tx.Date.dt.to_period("W-SUN")).Debit.sum().sort_index().iloc[1:-1]
    # Avoid partial boundary weeks and treating missing statements as zero.
    breaks = np.flatnonzero(np.diff(weeks.index.asi8) != 1)
    if len(breaks):
        weeks = weeks.iloc[breaks[-1] + 1 :]
    if len(weeks) < 12:
        return None
    y = weeks.to_numpy(dtype=float)
    if not y.any():
        return None
    start = max(8, len(y) - 8)
    hist = pd.DataFrame(
        {
            "Actual": y[start:],
            "Ridge": [predict(y[:i]) for i in range(start, len(y))],
            "4-week mean": [y[i - 4 : i].mean() for i in range(start, len(y))],
        },
        index=weeks.index[start:].start_time,
    )
    return hist, predict(y), y[-4:].mean(), (weeks.index[-1] + 1).start_time
