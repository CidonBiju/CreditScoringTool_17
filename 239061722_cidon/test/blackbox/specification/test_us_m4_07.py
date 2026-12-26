import unittest

from decision.risk_decision import assess_loan_request_suitability as assess
from decision.risk_decision import assess_repayment_affordability, calculate_max_loan_amount


class TestSuitability(unittest.TestCase):
    def test_limit_and_capacity(self):
        limit = calculate_max_loan_amount("Prime", 1000, 10)
        self.assertEqual(limit, 12000)
        for amount, payment, ok, suggestion, phrase in (
                (11000, 250, True, None, "within"),
                (13000, 250, False, 12000, "Recheck"),
                (11000, 300, False, None, "unaffordable"),
                (13000, 300, False, None, "also exceeds")):
            with self.subTest(amount=amount, payment=payment):
                capacity = assess_repayment_affordability(payment, 1000, 100)
                result = assess(amount, limit, capacity)
                self.assertIs(result["suitable"], ok)
                self.assertEqual(result["suggested_amount"], suggestion)
                self.assertIn(phrase, result["reason"])

    def test_no_limit(self):
        limit = calculate_max_loan_amount("High Risk", 1000, 10)
        for flag in (True, False):
            with self.subTest(flag=flag):
                result = assess(500, limit, {"affordable": flag})
                self.assertFalse(result["suitable"])
                self.assertIsNone(result["suggested_amount"])
                self.assertIn("No borrowing", result["reason"])
