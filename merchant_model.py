"""Local, supervised nearest-neighbour classifier for expense descriptions."""

import csv
from pathlib import Path
from functools import lru_cache
from typing import NamedTuple
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from categories import normalize, categorize


class Match(NamedTuple):
    category: str
    score: float
    example: str
    method: str


def clean(text):
    noise = set("upi pos imps neft ref txn payment paid card debit india indore".split())
    return " ".join(
        t
        for t in normalize(str(text)[:240]).split()
        if t not in noise and not any(c.isdigit() for c in t)
    )


def examples(split):
    with Path(__file__).with_name("merchant_examples.csv").open(encoding="utf8") as f:
        return [(r["merchant"], r["category"]) for r in csv.DictReader(f) if r["split"] == split]


@lru_cache(maxsize=1)
def train():
    data = examples("train")
    vec = TfidfVectorizer(analyzer="char_wb", ngram_range=(3, 5), sublinear_tf=True)
    return data, vec, vec.fit_transform([clean(x) for x, _ in data])


def classify(text):
    data, vec, matrix = train()
    query = clean(text)
    scores = cosine_similarity(vec.transform([query]), matrix)[0]
    index = int(scores.argmax())
    score = float(scores[index])
    name, label = data[index]
    rival = max(v for v, (_, cat) in zip(scores, data) if cat != label)
    accepted = score >= 0.34 and score - rival >= 0.08 and len(query) >= 4
    return Match(
        label if accepted else "Other", score, name if score else "", "ML" if accepted else "Review"
    )


def suggest(text):
    result = classify(text)
    rule = categorize(text)
    specific = rule not in ("UPI Transfers", "Income", "Other")
    if specific and result.method == "ML" and rule != result.category:
        return result._replace(category="Other", method="Conflict")
    if specific and result.method == "Review":
        return result._replace(category=rule, method="Keyword")
    return result


def report():
    rows = []
    for name, truth in examples("test"):
        rows.append(
            dict(
                Merchant=name,
                Expected=truth,
                Rules=categorize(name),
                ML=classify(name).category,
                Combined=suggest(name).category,
            )
        )
    return rows


if __name__ == "__main__":
    rows = report()
    for col in ("Rules", "ML", "Combined"):
        print(
            col,
            sum(r[col] == r["Expected"] for r in rows),
            "correct of",
            len(rows),
            sum(r[col] == "Other" for r in rows),
            "unassigned",
        )
    for row in rows:
        if row["Combined"] != row["Expected"]:
            print(row)
