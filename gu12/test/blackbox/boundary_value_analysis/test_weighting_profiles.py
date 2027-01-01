import unittest

from scoring.credit_scoring import apply_weighting_profile


class TestWeightingProfileRounding(unittest.TestCase):
    def test_conservative_rounds_only_the_final_score_to_nearest_even(self):
        # These inputs give 415.478, 415.5, 415.522 and 426.5 respectively.
        for payment, expected in ((12.76, 415), (12.77, 416), (12.78, 416), (17.77, 426)):
            with self.subTest(payment=payment):
                metrics = {
                    "payment_history": {"consistency_score": payment},
                    "dti": 75.18,
                    "overall_utilisation": {"utilisation": 71.18},
                }
                result = apply_weighting_profile(metrics, "Conservative")
                self.assertEqual(result["score"], expected)

    def test_missing_sections_are_distinct_from_zero_values(self):
        metrics = {"payment_history": {"consistency_score": 0}, "dti": 0,
                   "overall_utilisation": {"utilisation": 0}}
        self.assertEqual(apply_weighting_profile(metrics, "Conservative")["score"], 630)
        for field in metrics:
            with self.subTest(field=field), self.assertRaises(ValueError):
                apply_weighting_profile(dict(metrics, **{field: None}), "Conservative")
