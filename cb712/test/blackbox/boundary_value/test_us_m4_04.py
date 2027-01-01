import unittest

from decision.risk_decision import calculate_max_loan_amount as limit


class TestLoanBoundaries(unittest.TestCase):
    def test_dti(self):
        for dti, expected in ((0, 12000), (39.99, 12000), (40, 6000),
                              (40.01, 6000), (59.99, 6000), (60, 0),
                              (60.01, 0), (100, 0)):
            with self.subTest(dti=dti):
                self.assertEqual(limit("Prime", 1000, dti), expected)
        for dti in (-0.01, 100.01):
            with self.subTest(dti=dti), self.assertRaises(ValueError):
                limit("Prime", 1000, dti)

    def test_money(self):
        for income, expected in ((0.01, 0), (124.99, 0), (125, 500),
                                 (125.01, 500.04), (125.009, 500.03),
                                 (2499.99, 9999.96), (2500, 10000),
                                 (2500.01, 10000)):
            with self.subTest(income=income):
                self.assertEqual(limit("Subprime", income, 0), expected)
        self.assertEqual(limit("Prime", 4166.66, 0), 49999.92)
        self.assertEqual(limit("Prime", 4166.67, 0), 50000)
        self.assertEqual(limit("Near Prime", 3750, 0), 30000)
