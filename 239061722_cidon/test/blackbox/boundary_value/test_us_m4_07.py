import unittest

from decision.risk_decision import assess_loan_request_suitability as assess


class TestSuitabilityBoundaries(unittest.TestCase):
    def test_penny_either_side(self):
        for amount in (999.99, 1000, 1000.01):
            for flag in (True, False):
                with self.subTest(amount=amount, flag=flag):
                    result = assess(amount, 1000.0, {"affordable": flag})
                    self.assertIs(result["suitable"], flag and amount <= 1000)
                    self.assertEqual(result["suggested_amount"],
                                     1000 if flag and amount > 1000 else None)

    def test_zero_and_invalid_inputs(self):
        ok = {"affordable": True}
        self.assertTrue(assess(0.01, 0.01, ok)["suitable"])
        self.assertFalse(assess(0.01, 0, ok)["suitable"])
        for bad in (None, True, "20", -0.01, float("nan"), float("inf")):
            for args in ((bad, 500, ok), (500, bad, ok)):
                with self.subTest(args=args), self.assertRaises(ValueError):
                    assess(*args)
        with self.assertRaises(ValueError):
            assess(0, 500, ok)
        for bad in (None, [], {}, {"affordable": 1}, {"affordable": "False"}):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                assess(500, 500, bad)
