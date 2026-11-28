import unittest

from scoring.credit_scoring import rank_score_factors


class TestScoreTransparency(unittest.TestCase):
    def test_ranks_all_factors_when_each_sign_has_fewer_than_three(self):
        # EP: one positive and two negative factors, both groups below the limit.
        breakdown = {"payment_history": 88.0, "dti": -19.25, "utilisation": -13.75}

        result = rank_score_factors(breakdown)

        self.assertEqual(result["top_positive"], [("payment_history", 88.0)])
        self.assertEqual(result["top_negative"], [("dti", -19.25), ("utilisation", -13.75)])

    def test_returns_three_strongest_factors_of_each_sign_and_omits_zero(self):
        # EP: both groups exceed the limit and a neutral factor is present.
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

    def test_empty_and_neutral_breakdowns(self):
        # EP: neither input supplies a factor that explains a change in score.
        for breakdown in ({}, {"neutral": 0}):
            with self.subTest(breakdown=breakdown):
                self.assertEqual(rank_score_factors(breakdown), {
                    "top_positive": [], "top_negative": [],
                })

    def test_invalid_breakdown_partitions(self):
        # EP: invalid container, labels, point types and non-finite numbers.
        for breakdown in ([], {2: 1}, {"  ": 1}, {"x": True}, {"x": "1"},
                          {"x": float("nan")}, {"x": float("inf")}, {"x": -float("inf")}):
            with self.subTest(breakdown=breakdown), self.assertRaises(ValueError):
                rank_score_factors(breakdown)
