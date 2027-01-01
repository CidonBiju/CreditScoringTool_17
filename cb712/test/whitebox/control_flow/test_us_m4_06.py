import unittest

from decision.risk_decision import assess_repayment_affordability as assess


class TestAffordabilityBasis(unittest.TestCase):
    def test_independent_paths(self):
        inf = float("inf")
        invalid = ((True, 1000, 0), (0, 1000, 0), (inf, 1000, 0),
                   (100, None, 0), (100, 0, 0), (100, inf, 0),
                   (100, 1000, False), (100, 1000, -1), (100, 1000, inf),
                   (1e308, 1, 0))
        for args in invalid:
            with self.subTest(args=args), self.assertRaises(ValueError):
                assess(*args)

        for current, reason in ((1000, "Existing commitments"), (900, "no income"),
                                (500, "at least 60%"), (300, "at least 40%"),
                                (100, "below 40%")):
            with self.subTest(current=current):
                result = assess(100, 1000, current)
                self.assertIn(reason, result["reason"])
                self.assertIs(result["affordable"], current == 100)
