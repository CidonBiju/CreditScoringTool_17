import unittest

from decision.risk_decision import recommend_interest_rate as rate


class TestRateBasis(unittest.TestCase):
    def test_independent_paths(self):
        # One failing input for each of the seven validation predicates.
        invalid = ((None, 5000, 24), ("Other", 5000, 24), ("Prime", True, 24),
                   ("Prime", 0, 24), ("Prime", float("inf"), 24),
                   ("Prime", 5000, 1.5), ("Prime", 5000, 0))
        for args in invalid:
            with self.subTest(args=args), self.assertRaises(ValueError):
                rate(*args)

        # Prime seed, three alternate tiers, two amount and two term paths.
        valid = (("Prime", 5000, 24, 5), ("Near Prime", 5000, 24, 8),
                 ("Subprime", 5000, 24, 13), ("High Risk", 5000, 24, 20),
                 ("Prime", 10000, 24, 5.5), ("Prime", 25000, 24, 6),
                 ("Prime", 5000, 37, 5.75), ("Prime", 5000, 61, 6.5))
        for tier, amount, term, expected in valid:
            with self.subTest(tier=tier, amount=amount, term=term):
                self.assertEqual(rate(tier, amount, term), expected)
