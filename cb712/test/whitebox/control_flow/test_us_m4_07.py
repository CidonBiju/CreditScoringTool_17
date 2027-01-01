import unittest

from decision.risk_decision import assess_loan_request_suitability as assess


class TestSuitabilityBasis(unittest.TestCase):
    def test_independent_paths(self):
        ok = {"affordable": True}
        inf = float("inf")
        for args in ((True, 500, ok), (0, 500, ok), (inf, 500, ok),
                     (500, None, ok), (500, -1, ok), (500, inf, ok),
                     (500, 500, None), (500, 500, {})):
            with self.subTest(args=args), self.assertRaises(ValueError):
                assess(*args)
        for limit, flag, phrase in ((0, True, "No borrowing"),
                                    (500, False, "also exceeds"),
                                    (600, False, "unaffordable"),
                                    (500, True, "Recheck"),
                                    (600, True, "within")):
            with self.subTest(limit=limit, flag=flag):
                result = assess(600, limit, {"affordable": flag})
                self.assertIn(phrase, result["reason"])
                self.assertIs(result["suitable"], limit == 600 and flag)
