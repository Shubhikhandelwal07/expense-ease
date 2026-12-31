"""Reproducible windowed forecasts and offline payment review."""

import pandas as pd
import numpy as np
from sklearn.ensemble import IsolationForest
from ledger import predict


def calendar_estimate(daily, start):
    # Use each day-of-month's historical mean, shrinking rare dates towards the overall mean.
    target = pd.date_range(start, periods=7)
    avg = daily.mean()
    return sum(
        (past.sum() + avg) / (len(past) + 1)
        for day in target
        for past in [daily[daily.index.day == day.day]]
    )


def forecast(tx):
    if tx.empty:
        return None
    days = tx.groupby(tx.Date.dt.normalize()).Debit.sum().sort_index()
    weeks = days.groupby(days.index.to_period("W-SUN")).sum()
    gaps = np.flatnonzero(np.diff(weeks.index.asi8) != 1)
    if len(gaps):
        weeks = weeks.iloc[gaps[-1] + 1 :]
    weeks = weeks.iloc[1:-1]
    if len(weeks) < 12 or not weeks.sum():
        return None
    first = weeks.index[0].start_time

    def predictions(i):
        y = weeks.iloc[:i].to_numpy(float)
        start = first + pd.Timedelta(weeks=i)
        series = days.reindex(pd.date_range(first, start - pd.Timedelta(days=1)), fill_value=0)
        return {
            "4-week mean": y[-4:].mean(),
            "Ridge": predict(y),
            "Calendar": calendar_estimate(series, start),
        }

    start = max(8, len(weeks) - 8)
    history = pd.DataFrame(
        [dict(Actual=weeks.iloc[i], **predictions(i)) for i in range(start, len(weeks))],
        index=weeks.index[start:].start_time,
    )
    errors = history.drop(columns="Actual").sub(history.Actual, axis=0).abs().mean()
    return (
        history,
        errors,
        predictions(len(weeks)),
        weeks.index[-1].start_time + pd.Timedelta(days=7),
    )


def review(tx):
    d = tx[tx.Debit > 0].sort_values("Date", kind="stable").reset_index(drop=True).copy()
    d["Merchant"] = d.Merchant.astype(str)
    d["Key"] = d.Merchant.str.casefold().str.strip().str.replace(r"\s+", " ", regex=True)
    d["Category"] = d.Category.fillna("Other")
    notes = [[] for _ in range(len(d))]
    dup = d.groupby(["Key", "Debit"]).Date.diff().dt.total_seconds().le(3 * 86400)
    medians = d.groupby("Category").Debit.transform("median")
    counts = d.groupby("Category").Debit.transform("size")
    for i, r in d.iterrows():
        if dup[i]:
            notes[i].append("Same merchant and amount within 3 days")
        if r.Debit >= 10000 and r.Debit % 1000 == 0 and r.Category not in ("Rent", "Investments"):
            notes[i].append("Large round amount")
        if counts[i] >= 5 and r.Debit > 3 * medians[i]:
            notes[i].append("Over 3 times category median")
    d["Score"] = np.nan
    if len(d) >= 30:
        features = np.column_stack(
            [
                np.log1p(d.Debit),
                np.log(d.Debit / medians),
                np.log1p(d.groupby("Key").Debit.transform("size")),
                d.Date.dt.dayofweek,
                d.Date.dt.day,
            ]
        )
        model = IsolationForest(n_estimators=100, random_state=19, max_samples=min(256, len(d)))
        score = -model.fit(features).score_samples(features)
        d["Score"] = score
        # Do not force a fixed fraction of payments to be flagged.
        for i in np.flatnonzero(score >= 0.64):
            notes[i].append("Unusual combination of payment features")
    d["Median"] = medians
    d["Reason"] = [" · ".join(row) for row in notes]
    return d


def demo_rows(tx):
    """A temporary test scenario that never changes the ledger."""
    end = tx.Date.max()
    return pd.concat(
        [
            tx,
            pd.DataFrame(
                [
                    dict(
                        Date=end,
                        Merchant="Demo cafe",
                        Category="Dining",
                        Debit=v,
                        Credit=0,
                        Source="Example",
                    )
                    for v in (620, 620, 18000)
                ]
            ),
        ],
        ignore_index=True,
    )
