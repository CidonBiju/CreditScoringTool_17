import math
import unittest

from scoring.credit_scoring import rank_score_factors


class TestRankingBoundaries(unittest.TestCase):
    def test_counts_just_below_at_and_above_the_limit(self):
        # BVA: exercise the three-factor limit independently on both signs.
        for count in (2, 3, 4):
            with self.subTest(count=count):
                breakdown = {}
                for value in range(1, count + 1):
                    breakdown[f"plus_{value}"] = value
                    breakdown[f"minus_{value}"] = -value
                strongest = range(count, max(0, count - 3), -1)
                self.assertEqual(rank_score_factors(breakdown), {
                    "top_positive": [(f"plus_{v}", v) for v in strongest],
                    "top_negative": [(f"minus_{v}", -v) for v in strongest],
                })

    def test_neighbours_of_zero_and_both_signed_zeros(self):
        # BVA: the adjacent representable floats straddle the neutral boundary.
        tiny = math.nextafter(0.0, 1.0)
        breakdown = {"gain": tiny, "neutral": 0.0, "also_neutral": -0.0, "loss": -tiny}
        self.assertEqual(rank_score_factors(breakdown), {
            "top_positive": [("gain", tiny)], "top_negative": [("loss", -tiny)],
        })

    def test_tied_third_and_fourth_factors_keep_input_order(self):
        # BVA: deliberately put Z before A so alphabetical tie-breaking fails.
        breakdown = {"p": 8, "q": 7, "z": 5, "a": 5, "n": -9, "m": -6, "y": -4, "b": -4}
        self.assertEqual(rank_score_factors(breakdown), {
            "top_positive": [("p", 8), ("q", 7), ("z", 5)],
            "top_negative": [("n", -9), ("m", -6), ("y", -4)],
        })
