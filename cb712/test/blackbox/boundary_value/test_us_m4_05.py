import unittest

from decision.risk_decision import recommend_interest_rate as rate


class TestRateBoundaries(unittest.TestCase):
    def test_amount_cutoffs_in_pounds(self):
        for amount, expected in (
                (0.01, 5), (9999.99, 5), (10000, 5.5), (10000.01, 5.5),
                (24999.99, 5.5), (25000, 6), (25000.01, 6)):
            with self.subTest(amount=amount):
                self.assertEqual(rate("Prime", amount, 12), expected)
        for amount in (-0.01, 0):
            with self.subTest(amount=amount), self.assertRaises(ValueError):
                rate("Prime", amount, 12)

    def test_term_cutoffs_in_months(self):
        for term, expected in ((1, 8), (35, 8), (36, 8), (37, 8.75),
                               (59, 8.75), (60, 8.75), (61, 9.5)):
            with self.subTest(term=term):
                self.assertEqual(rate("Near Prime", 5000, term), expected)
        for term in (-1, 0):
            with self.subTest(term=term), self.assertRaises(ValueError):
                rate("Near Prime", 5000, term)
