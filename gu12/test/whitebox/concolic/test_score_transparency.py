import unittest

from scoring.credit_scoring import rank_score_factors


class TestConcolicRanking(unittest.TestCase):
    def test_reverse_sign_decisions_from_positive_to_negative_to_zero(self):
        # Concolic: preserve the name and numeric guards while negating sign predicates.
        data = {"anchor": 5, "delta": 2.0}
        self.assertEqual(rank_score_factors(data), {
            "top_positive": [("anchor", 5), ("delta", 2.0)], "top_negative": [],
        })
        data["delta"] = -2.0
        self.assertEqual(rank_score_factors(data), {
            "top_positive": [("anchor", 5)], "top_negative": [("delta", -2.0)],
        })
        data["delta"] = -0.0
        self.assertEqual(rank_score_factors(data), {
            "top_positive": [("anchor", 5)], "top_negative": [],
        })

    def test_reverse_finiteness_guard(self):
        # Concolic: change one finite float to infinity while preserving type and label.
        data = {"delta": 2.0}
        self.assertEqual(rank_score_factors(data)["top_positive"], [("delta", 2.0)])
        data["delta"] = float("inf")
        with self.assertRaisesRegex(ValueError, "^factor points must be finite$"):
            rank_score_factors(data)
