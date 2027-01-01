import unittest

from decision.risk_decision import calculate_max_loan_amount as limit


class TestLoanSpecification(unittest.TestCase):
    def test_recommendations(self):
        for tier, normal, reduced in (
                ("Prime", 24000, 12000), ("Near Prime", 16000, 8000),
                ("Subprime", 8000, 4000), ("High Risk", 0, 0)):
            for dti, expected in ((20, normal), (45, reduced), (65, 0)):
                with self.subTest(tier=tier, dti=dti):
                    self.assertEqual(limit(tier, 2000, dti), expected)

    def test_bad_inputs_even_when_ineligible(self):
        for args in (("Low", 1000, 0), (None, 1000, 20), ("Prime", True, 0),
                     ("High Risk", 0, 90), ("High Risk", 100, False),
                     ("Prime", float("inf"), 0), ("Prime", float("nan"), 0),
                     ("Prime", 1000, float("nan")), ("Prime", 1000, "40")):
            with self.subTest(args=args), self.assertRaises(ValueError):
                limit(*args)

    def test_classification_integration(self):
        from decision.risk_decision import classify_risk_category
        profile = {"dti": 40, "overall_utilisation": {"utilisation": 10},
                   "payment_history": {"severe_events": 0}}
        tier = classify_risk_category(750, profile)
        self.assertEqual(limit(tier, 2500, profile["dti"]), 10000.0)
