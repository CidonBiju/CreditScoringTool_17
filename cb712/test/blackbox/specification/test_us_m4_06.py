import unittest

from decision.risk_decision import assess_repayment_affordability as assess


class TestAffordabilitySpecification(unittest.TestCase):
    def test_combined_payments_and_reason(self):
        for payment, current, percent, expected, phrase in (
                (300, 0, 15, True, "below 40%"),
                (300, 500, 40, False, "at least 40%"),
                (300, 900, 60, False, "at least 60%"),
                (300, 1700, 100, False, "no income"),
                (300, 2100, 120, False, "Existing commitments")):
            with self.subTest(current=current):
                result = assess(payment, 2000, current)
                self.assertEqual(set(result), {"affordable", "repayment_ratio", "reason"})
                self.assertIs(result["affordable"], expected)
                self.assertIsInstance(result["repayment_ratio"], float)
                self.assertEqual(result["repayment_ratio"], percent)
                self.assertIn(phrase, result["reason"])

    def test_invalid_money(self):
        for index, field in enumerate(("repayment", "income", "commitments")):
            for value in (None, True, "100", -1, float("nan"), float("inf"), -float("inf")):
                args = [100, 2000, 0]
                args[index] = value
                with self.subTest(args=args), self.assertRaisesRegex(ValueError, field):
                    assess(*args)

    def test_salaried_debt_handoff(self):
        from metrics.financial_metrics import calculate_dti
        # Housing 500, existing loan 100, card minimum 50 and new loan 250.
        projected = calculate_dti(2500, "salaried", 500, 100 + 250, 1000, 50)
        result = assess(250, 2500, 500 + 100 + 50)
        self.assertEqual(result["repayment_ratio"], projected)
        self.assertTrue(result["affordable"])
