import unittest

from decision.risk_decision import recommend_interest_rate as rate


class TestRateSpecification(unittest.TestCase):
    def test_base_rates(self):
        for tier, expected in (("Prime", 5.0), ("Near Prime", 8.0),
                               ("Subprime", 13.0), ("High Risk", 20.0)):
            with self.subTest(tier=tier):
                result = rate(tier, 5000, 24)
                self.assertIsInstance(result, float)
                self.assertEqual(result, expected)

    def test_combined_adjustments(self):
        for tier, amount, months, expected in (
                ("Prime", 30000, 72, 7.5), ("Near Prime", 12000, 48, 9.25),
                ("Subprime", 8000, 84, 14.5), ("High Risk", 12500, 24, 20.5)):
            with self.subTest(tier=tier, amount=amount, months=months):
                self.assertEqual(rate(tier, amount, months), expected)

    def test_invalid_arguments(self):
        for tier in (None, [], "Low", "", "prime"):
            with self.subTest(tier=tier), self.assertRaisesRegex(ValueError, "risk"):
                rate(tier, 5000, 24)
        for amount in (True, None, "500", 0, -1, float("nan"), float("inf"),
                       float("-inf")):
            with self.subTest(amount=amount), self.assertRaisesRegex(ValueError, "amount"):
                rate("Prime", amount, 24)
        for months in (False, None, "24", 24.0, 0, -1):
            with self.subTest(months=months), self.assertRaisesRegex(ValueError, "term"):
                rate("Prime", 5000, months)

    def test_risk_and_limit_handoff(self):
        from decision.risk_decision import classify_risk_category, calculate_max_loan_amount
        profile = {"dti": 40, "overall_utilisation": {"utilisation": 10},
                   "payment_history": {"severe_events": 0}}
        tier = classify_risk_category(750, profile)
        amount = calculate_max_loan_amount(tier, 2500, profile["dti"])
        self.assertEqual((tier, amount), ("Near Prime", 10000))
        self.assertEqual(rate(tier, amount, 48), 9.25)
        self.assertEqual(calculate_max_loan_amount("High Risk", 2500, 40), 0)
