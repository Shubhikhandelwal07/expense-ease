"""TY 2026–27. Only the resident, normal-rate scenarios documented in README."""

from dataclasses import dataclass, asdict
from decimal import Decimal as D


@dataclass(frozen=True)
class Case:
    salary: int = 0
    profit: int = 0
    savings: int = 0
    fixed: int = 0
    age: int = 30
    hra: int = 0
    home: int = 0
    investments: int = 0
    nps: int = 0
    family: int = 0
    parents: int = 0
    senior_family: bool = False
    senior_parent: bool = False
    withheld: int = 0
    paid: int = 0
    education: int = 0

    @property
    def gross(self):
        return self.salary + self.profit + self.savings + self.fixed


def nearest10(amount):
    return ((int(amount) + 5) // 10) * 10


def estimate(p, new):
    if any(v < 0 for v in asdict(p).values()) or not 18 <= p.age <= 110:
        raise ValueError("Check age and negative amounts.")
    if not 0 < p.gross <= 5000000:
        raise ValueError(
            "Enter income above zero and up to ₹50 lakh. Larger cases need a surcharge review."
        )
    if p.hra > p.salary or p.home > 200000:
        raise ValueError(
            "Review HRA and home interest. HRA cannot exceed salary and this scenario supports up to ₹2 lakh of eligible interest."
        )
    senior = p.age >= 60
    hra = 0 if new else p.hra
    standard = min(p.salary - hra, 75000 if new else 50000)
    before = p.gross - hra - standard
    if not new and p.home > before:
        raise ValueError(
            "This scenario involves an unabsorbed property loss. Seek a manual review."
        )
    claims = {
        "Home interest (eligible amount)": p.home,
        "Eligible savings · §123": min(p.investments, 150000),
        "Additional NPS · §124(3)": min(p.nps, 50000),
        "Education loan interest · §129": p.education,
        "Family premium · §126": min(p.family, 50000 if p.senior_family else 25000),
        "Parents’ premium · §126": min(p.parents, 50000 if p.senior_parent else 25000),
        "Deposit interest · §153": (
            min(p.savings + p.fixed, 50000) if senior else min(p.savings, 10000)
        ),
    }
    remaining = before
    for k, v in claims.items():
        claims[k] = min(v, remaining) if not new else 0
        remaining -= claims[k]
    income = nearest10(remaining)
    base = 500000 if p.age >= 80 else 300000 if senior else 250000
    bands = (
        [
            (400000, 0),
            (800000, 5),
            (1200000, 10),
            (1600000, 15),
            (2000000, 20),
            (2400000, 25),
            (5000000, 30),
        ]
        if new
        else [(base, 0), (500000, 5), (1000000, 20), (5000000, 30)]
    )
    lower = 0
    tax = D(0)
    detail = []
    for top, rate in bands:
        part = max(0, min(income, top) - lower)
        charge = D(part * rate) / 100
        if part:
            detail.append((lower, top, rate, part, charge))
        tax += charge
        lower = top
    rebate = (
        min(tax, 60000)
        if new and income <= 1200000
        else min(tax, 12500) if not new and income <= 500000 else 0
    )
    relief = max(0, tax - (income - 1200000)) if new and income > 1200000 else 0
    cess = (tax - rebate - relief) * D("0.04")
    total = tax - rebate - relief + cess
    net = total - p.withheld - p.paid
    rows = {
        "Income before adjustments": p.gross,
        "HRA (eligible amount)": hra,
        "Standard deduction · §19": standard,
        **claims,
        "Taxable income · §516": income,
        "Slab tax": tax,
        "Rebate · §156": rebate,
        "Marginal relief · §156": relief,
        "Health & education cess": cess,
        "Annual tax before credits": total,
        "TDS / TCS": p.withheld,
        "Advance paid": p.paid,
        "Due (+) or excess (−)": nearest10(abs(net)) * (1 if net >= 0 else -1),
    }
    return rows, detail


def schedule(p, annual):
    base = D(annual) - p.withheld
    if base < 10000 or (p.age >= 60 and not p.profit):
        return []
    return [
        (day, pct, base * pct / 100)
        for day, pct in zip(
            ("15 Jun 2026", "15 Sep 2026", "15 Dec 2026", "15 Mar 2027"), (15, 45, 75, 100)
        )
    ]
