import unittest

from scoring.credit_scoring import rank_score_factors


class TestScoreTransparency(unittest.TestCase):
    def test_ranks_all_factors_when_each_sign_has_fewer_than_three(self):
        breakdown = {"payment_history": 88.0, "dti": -19.25, "utilisation": -13.75}

        result = rank_score_factors(breakdown)

        self.assertEqual(result["top_positive"], [("payment_history", 88.0)])
        self.assertEqual(result["top_negative"], [("dti", -19.25), ("utilisation", -13.75)])

    def test_returns_three_strongest_factors_of_each_sign_and_omits_zero(self):
        breakdown = {
            "account_age": 3.0,
            "recent_enquiries": -2.0,
            "credit_mix": 11.0,
            "dti": -18.0,
            "balance_change": 0.0,
            "payment_history": 26.0,
            "utilisation": -7.0,
            "income_stability": 16.0,
            "late_payments": -31.0,
        }

        result = rank_score_factors(breakdown)

        self.assertEqual(
            result["top_positive"],
            [("payment_history", 26.0), ("income_stability", 16.0), ("credit_mix", 11.0)],
        )
        self.assertEqual(
            result["top_negative"],
            [("late_payments", -31.0), ("dti", -18.0), ("utilisation", -7.0)],
        )
