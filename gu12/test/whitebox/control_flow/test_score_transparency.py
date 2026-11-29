import unittest

from scoring.credit_scoring import rank_score_factors


class TestRankingControlFlow(unittest.TestCase):
    def test_loop_exits_and_accumulates_each_sign(self):
        # Control flow: skip the loop, then traverse all three sign outcomes.
        self.assertEqual(rank_score_factors({}), {"top_positive": [], "top_negative": []})
        data = {"weak": 2, "ignored": 0, "strong": 9.5, "debt": -4}
        before = list(data.items())
        self.assertEqual(rank_score_factors(data), {
            "top_positive": [("strong", 9.5), ("weak", 2)], "top_negative": [("debt", -4)],
        })
        self.assertEqual(list(data.items()), before)

    def test_each_validation_exit_after_a_valid_prefix(self):
        # Control flow: exercise every error exit, including a later loop iteration.
        for data, message in (
            (None, "score_breakdown must be a dictionary"),
            ({"p": 1, 0: 3}, "factor names must be non-blank strings"),
            ({"p": 1, "": 0}, "factor names must be non-blank strings"),
            ({"p": 1, "q": False}, "factor points must be numeric"),
            ({"p": 1, "q": float("nan")}, "factor points must be finite"),
        ):
            with self.subTest(data=data), self.assertRaises(ValueError) as error:
                rank_score_factors(data)
            self.assertEqual(str(error.exception), message)
