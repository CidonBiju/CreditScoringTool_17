import unittest

from scoring.credit_scoring import generate_score_summary


class TestSymbolicSummary(unittest.TestCase):
    def test_error_witnesses(self):
        # Symbolic execution: E1-E7 negate the next guard with all earlier guards satisfied.
        empty = {"top_positive": [], "top_negative": []}
        for path, score, factors, reason in (
            ("E1", 299, empty, "score must"), ("E2", 575, [], "dictionary"),
            ("E3", 575, {"top_positive": []}, "top_negative must"),
            ("E4", 575, dict(empty, top_positive=[("x",)]), "pair"),
            ("E5", 575, dict(empty, top_positive=[(" ", 2)]), "non-blank"),
            ("E6", 575, dict(empty, top_positive=[("x", float("inf"))]), "finite"),
            ("E7", 575, dict(empty, top_positive=[("x", -2)]), "sign"),
        ):
            with self.subTest(path=path), self.assertRaisesRegex(ValueError, reason):
                generate_score_summary(score, factors)

    def test_non_error_witnesses(self):
        # Symbolic execution: P0, P1, P2 and P3 solve count, magnitude and rounding constraints.
        empty = {"top_positive": [], "top_negative": []}
        self.assertEqual(generate_score_summary(575, empty),
                         "Your credit score is 575. No factors raised or lowered your score.")
        for path, points, text in (("P1", 0.009, "less than 0.01 points"),
                                   ("P2", 0.999, "1 point"), ("P3", 1.25, "1.25 points")):
            with self.subTest(path=path):
                data = dict(empty, top_positive=[("payment_history", points)])
                self.assertEqual(generate_score_summary(575, data),
                                 f"Your credit score is 575. Your payment history raised your score by {text}.")

    def test_composed_path(self):
        # Symbolic execution: concatenate P3 and P2 then exhaust both iterators.
        data = {"top_positive": [("credit_mix", 2)], "top_negative": [("dti", -1)]}
        self.assertEqual(
            generate_score_summary(576, data),
            "Your credit score is 576. Your credit mix raised your score by 2 points. "
            "Your debt relative to your income lowered your score by 1 point.",
        )
