import unittest
from datetime import date
from assistant import respond, rule_search
from scenarios import Case, estimate
from statements import sample
from guide import build, income


class Questions(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tx = sample(date(2026, 12, 31))

    def ask(self, q, topic=None):
        return respond(q, self.tx, 40000, None, [], 57, str, topic)

    def test_followup(self):
        a = self.ask("Dining this month")
        b = self.ask("And last month?", a[2])
        self.assertIn("Dining", b[0])
        self.assertIn("Nov 2026", b[1])
        self.assertIn("Dec 2026", a[1])

    def test_hinglish(self):
        self.assertEqual(self.ask("Kitna paisa bacha?")[2][0], "net")

    def test_empty(self):
        self.assertIn("No entries", respond("Spending", self.tx.iloc[:0], 0, None, [], 0, str)[1])

    def test_tax_terms(self):
        for token, num in [("80D", "§126"), ("80E", "§129"), ("80C", "§123")]:
            self.assertEqual(rule_search("what is " + token.lower())[0], num)
        self.assertIsNone(rule_search("section 99999"))

    def test_unsupported(self):
        self.assertIn("Outside", self.ask("calculate crypto tax")[1])

    def test_tax_independent(self):
        self.assertIn("No saved", self.ask("my tax")[1])

    def test_loan(self):
        p = build(
            dict(source=income[0], salary=1400000, age=30, extras=["education"], education=10000)
        )
        self.assertEqual(estimate(p, False)[0]["Taxable income · §516"], 1340000)
        self.assertEqual(estimate(p, True)[0]["Taxable income · §516"], 1325000)

    def test_unknown(self):
        self.assertIn("couldn't", self.ask("zzzff")[1])
