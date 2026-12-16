import unittest

from scoring.credit_scoring import generate_score_summary


class TestSummaryControlFlow(unittest.TestCase):
    def test_guard_exits_and_second_group_failure(self):
        # Control flow: short-circuit each container guard before any text is returned.
        good = {"top_positive": [("x", 3)], "top_negative": []}
        for score, factors, error in (
            (False, good, "score must"), (851, good, "score must"), (630, None, "factors must"),
            (630, {}, "top_positive must"), (630, dict(good, top_negative=None), "top_negative must"),
            (630, dict(good, top_negative=[("x", -1)] * 4), "top_negative must"),
        ):
            with self.subTest(error=error), self.assertRaisesRegex(ValueError, error):
                generate_score_summary(score, factors)

    def test_reject_bad_entry_after_a_valid_prefix(self):
        # Control flow: force each inner guard on iteration two of the second group.
        for bad, message in (
            ([], "pair"), (("x",), "pair"), ((3, -1), "non-blank"), ((" ", -1), "non-blank"),
            (("x", False), "finite"), (("x", float("-inf")), "finite"), (("x", 0), "sign"),
            (("x", 2), "sign"),
        ):
            factors = {"top_positive": [("a", 1)], "top_negative": [("b", -5), bad]}
            with self.subTest(bad=bad), self.assertRaisesRegex(ValueError, message):
                generate_score_summary(600, factors)

    def test_empty_and_repeated_iterations(self):
        # Control flow: skip both lists, then exhaust two populated groups.
        data = {"top_positive": [], "top_negative": []}
        self.assertIn("No factors", generate_score_summary(575, data))
        data.update(top_positive=[("loan_age", 2), ("__", 1)], top_negative=[("dti", -0.001)])
        self.assertEqual(
            generate_score_summary(578, data),
            "Your credit score is 578. Your loan age raised your score by 2 points. "
            "Another factor raised your score by 1 point. "
            "Your debt relative to your income lowered your score by less than 0.01 points.",
        )
