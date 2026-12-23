import unittest

from decision.risk_decision import assess_repayment_affordability as assess


class TestAffordabilityConstraints(unittest.TestCase):
    def test_solve_for_new_payment(self):
        # For income I and current debt C, solve 100*(C+P) >= k*I
        # for the smallest whole-penny repayment P. Test both sides.
        for income, current in ((100000, 0), (123457, 12345), (250000, 50000)):
            for k, below, reached in ((40, "below 40%", "at least 40%"),
                                      (60, "at least 40%", "at least 60%"),
                                      (100, "at least 60%", "no income")):
                first = (k * income + 99) // 100 - current
                for payment, phrase in ((first - 1, below), (first, reached)):
                    with self.subTest(income=income, k=k, payment=payment):
                        result = assess(payment / 100, income / 100, current / 100)
                        self.assertIn(phrase, result["reason"])
                        self.assertIs(result["affordable"], k == 40 and payment < first)

    def test_no_available_income(self):
        for current in (1000, 1001):
            with self.subTest(current=current):
                self.assertIn("Existing commitments", assess(1, 1000, current)["reason"])
