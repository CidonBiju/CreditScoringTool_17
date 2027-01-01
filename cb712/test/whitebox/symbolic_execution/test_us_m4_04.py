import unittest

from decision.risk_decision import calculate_max_loan_amount as limit


class TestLoanConstraints(unittest.TestCase):
    def test_solutions(self):
        # Solve 500 <= income * adjusted_months < cap in whole pounds.
        for tier, months, cap in (("Prime", 12, 50000), ("Near Prime", 8, 30000),
                                  ("Subprime", 4, 10000)):
            for dti in (0, 40):
                m = months if dti == 0 else months // 2
                lower = (500 + m - 1) // m
                upper = (cap - 1) // m
                for income, result in ((lower - 1, 0), (lower, lower * m),
                                       (upper, upper * m), (upper + 1, cap)):
                    with self.subTest(tier=tier, income=income, dti=dti):
                        self.assertEqual(limit(tier, income, dti), result)
