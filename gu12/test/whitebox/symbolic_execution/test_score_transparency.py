import unittest

from scoring.credit_scoring import rank_score_factors


class TestSymbolicRanking(unittest.TestCase):
    def test_invalid_leaves_of_the_symbolic_tree(self):
        # Symbolic execution: one concrete witness per invalid path, P1–P5.
        for path, data, message in (
            ("P1", [], "score_breakdown must be a dictionary"),
            ("P2", {1: 4}, "factor names must be non-blank strings"),
            ("P3", {" ": 4}, "factor names must be non-blank strings"),
            ("P4", {"fee": "4"}, "factor points must be numeric"),
            ("P5", {"fee": float("inf")}, "factor points must be finite"),
        ):
            with self.subTest(path=path), self.assertRaises(ValueError) as error:
                rank_score_factors(data)
            self.assertEqual(str(error.exception), message)

    def test_valid_sign_paths_and_loop_exit(self):
        # Symbolic execution: P6–P8 for finite floats and integers; P0 skips the loop.
        empty = {"top_positive": [], "top_negative": []}
        self.assertEqual(rank_score_factors({}), empty)
        for points in (2, 2.5, -2, -2.5, 0, -0.0):
            with self.subTest(points=points):
                pair = [("metric", points)]
                self.assertEqual(rank_score_factors({"metric": points}), {
                    "top_positive": pair if points > 0 else [],
                    "top_negative": pair if points < 0 else [],
                })
