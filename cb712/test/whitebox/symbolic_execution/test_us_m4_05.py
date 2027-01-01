import unittest

from decision.risk_decision import recommend_interest_rate as rate


class TestRateConstraints(unittest.TestCase):
    def test_valid_path_solutions(self):
        # Solve the amount and term inequalities over positive pence and
        # whole months. Take the least solution in each feasible interval.
        amounts = ((1, 999999, 0), (1000000, 2499999, 50), (2500000, None, 100))
        terms = ((1, 36, 0), (37, 60, 75), (61, None, 150))
        tiers = (("Prime", 500), ("Near Prime", 800),
                 ("Subprime", 1300), ("High Risk", 2000))
        for tier, base in tiers:
            for pence, last_penny, amount_bp in amounts:
                for months, last_month, term_bp in terms:
                    with self.subTest(tier=tier, pence=(pence, last_penny),
                                      months=(months, last_month)):
                        expected = (base + amount_bp + term_bp) / 100
                        self.assertEqual(rate(tier, pence / 100, months), expected)
