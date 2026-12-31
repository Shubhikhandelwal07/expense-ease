import unittest
from guide import flow, build, income
from scenarios import estimate


class GuideTests(unittest.TestCase):
    def test_period(self):
        d = dict(source=income[0], age=30, salary=110000, period="Monthly")
        self.assertEqual(build(dict(d,period="Yearly")).salary,110000)
        self.assertEqual(build(d).salary, 1320000)

    def test_skipped_fields(self):
        d = dict(source=income[1], age=29, profit=800000, salary=100000, parents=20000, extras=[])
        self.assertEqual(build(d).gross, 800000)
        self.assertEqual(build(d).parents, 0)

    def test_family(self):
        d = dict(
            source=income[2],
            age=33,
            profit=50000,
            salary=1000000,
            parents=40000,
            senior_parent=True,
            extras=["parents"],
        )
        self.assertIn("senior_parent", flow(d))
        self.assertEqual(build(d).gross, 1050000)

    def test_example(self):
        d = dict(source=income[0], age=30, salary=1300000, extras=["withheld"], withheld=20000)
        self.assertEqual(estimate(build(d), True)[0]["Due (+) or excess (−)"], 6000)
