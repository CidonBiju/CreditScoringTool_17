import unittest

from decision.risk_decision import calculate_max_loan_amount as limit


class TestLoanBasis(unittest.TestCase):
    def test_independent_paths(self):
        cases = (
            (None, 1000, 10, None), ("Other", 1000, 10, None),
            ("Prime", None, 10, None), ("Prime", 0, 10, None),
            ("Prime", float("inf"), 10, None), ("Prime", 1000, None, None),
            ("Prime", 1000, -1, None), ("Prime", 1000, 101, None),
            ("High Risk", 1000, 10, 0), ("Prime", 1000, 60, 0),
            ("Prime", 1000, 10, 12000), ("Near Prime", 1000, 10, 8000),
            ("Subprime", 1000, 10, 4000), ("Prime", 1000, 40, 6000),
            ("Prime", 1, 10, 0), ("Prime", 5000, 10, 50000))
        for tier, income, dti, expected in cases:
            with self.subTest(tier=tier, income=income, dti=dti):
                if expected is None:
                    with self.assertRaises(ValueError):
                        limit(tier, income, dti)
                else:
                    self.assertEqual(limit(tier, income, dti), expected)
