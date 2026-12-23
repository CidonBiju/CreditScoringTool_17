import unittest

from decision.risk_decision import assess_repayment_affordability as assess


class TestAffordabilityBoundaries(unittest.TestCase):
    def test_penny_either_side(self):
        # Income 1000, current debt 100. Vary only the new payment.
        for payment, expected, phrase in (
                (299.99, True, "below 40%"), (300, False, "at least 40%"),
                (300.01, False, "at least 40%"), (499.99, False, "at least 40%"),
                (500, False, "at least 60%"), (500.01, False, "at least 60%"),
                (899.99, False, "at least 60%"), (900, False, "no income"),
                (900.01, False, "no income")):
            with self.subTest(payment=payment):
                result = assess(payment, 1000, 100)
                self.assertIs(result["affordable"], expected)
                self.assertIn(phrase, result["reason"])
                self.assertAlmostEqual(result["repayment_ratio"], (payment + 100) / 10)

    def test_existing_commitments_and_zero(self):
        for current in (999.99, 1000, 1000.01):
            with self.subTest(current=current):
                reason = assess(1, 1000, current)["reason"]
                self.assertEqual(reason.startswith("Existing"), current >= 1000)
        for args in ((0, 1000, 0), (1, 0, 0), (1, 1000, -0.01)):
            with self.subTest(args=args), self.assertRaises(ValueError):
                assess(*args)
        self.assertTrue(assess(0.01, 1000, 0)["affordable"])
        self.assertEqual(assess(0.01, 0.01, 0)["repayment_ratio"], 100)
        self.assertFalse(assess(0.1, 0.75, 0.2)["affordable"])
        self.assertTrue(assess(3999.99, 10000, 0)["affordable"])
