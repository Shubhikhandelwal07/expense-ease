import unittest
from overview import summary


class DashboardTests(unittest.TestCase):
    def test_demo(self):
        left, fraction = summary(108403, 58231)
        self.assertEqual(left, 50172)
        self.assertEqual(round(fraction * 100), 46)

    def test_no_inflow(self):
        self.assertEqual(summary(0, 250), (-250, None))

    def test_shortfall(self):
        self.assertEqual(summary(500, 750), (-250, -0.5))
