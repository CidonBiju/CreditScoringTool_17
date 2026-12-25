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
