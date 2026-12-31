import unittest
from scenarios import Case, estimate, schedule, nearest10


def tax(new=True, **kw):
    return estimate(Case(**kw), new)[0]["Annual tax before credits"]


class Checks(unittest.TestCase):
    def test_salary(self):
        for s, t in [(1275000, 0), (1300000, 26000), (2475000, 312000)]:
            self.assertEqual(tax(salary=s), t)

    def test_old(self):
        self.assertEqual(tax(False, salary=550000), 0)
        for age, t in [(30, 117000), (60, 114400), (80, 104000)]:
            self.assertEqual(tax(False, salary=1050000, age=age), t)

    def test_caps(self):
        p = Case(
            salary=1800000,
            family=77000,
            parents=90000,
            senior_parent=True,
            nps=80000,
            investments=180000,
            savings=23000,
            fixed=42000,
        )
        self.assertEqual(estimate(p, False)[0]["Taxable income · §516"], 1530000)
        self.assertEqual(estimate(p, True)[0]["Taxable income · §516"], 1790000)

    def test_credits(self):
        p = Case(salary=1300000, withheld=21000, paid=7000)
        self.assertEqual(estimate(p, True)[0]["Due (+) or excess (−)"], -2000)

    def test_advance(self):
        self.assertFalse(schedule(Case(age=60), 10000))
        self.assertFalse(schedule(Case(withheld=1), 10000))
        self.assertEqual(schedule(Case(profit=1, age=60), 10000)[1][2], 4500)

    def test_limits(self):
        for p in (
            Case(),
            Case(profit=-1),
            Case(salary=5000001),
            Case(hra=101, salary=100),
            Case(salary=500, home=4000),
        ):
            with self.assertRaises(ValueError):
                estimate(p, False)
        self.assertEqual(nearest10(104), 100)
        self.assertEqual(nearest10(105), 110)

    def test_new_against_threshold_formula(self):
        import random

        rng = random.Random(15)
        for _ in range(10000):
            salary = rng.randint(1, 5000000)
            x = nearest10(max(salary - 75000, 0))
            raw = sum(max(0, x - k) for k in range(400000, 2400001, 400000)) / 20
            expected = max(0, min(raw, x - 1200000)) * 1.04
            self.assertAlmostEqual(float(tax(salary=salary)), expected)
