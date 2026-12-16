import unittest

from scoring.credit_scoring import generate_score_summary


class TestSummaryPartitions(unittest.TestCase):
    def test_mixed_factors_explain_the_score_in_rank_order(self):
        # Equivalence partitioning: both groups populated, whole and fractional points.
        factors = {
            "top_positive": [("payment_history", 88.0)],
            "top_negative": [("dti", -19.25), ("utilisation", -13.75)],
        }
        self.assertEqual(
            generate_score_summary(630, factors),
            "Your credit score is 630. Your payment history raised your score by 88 points. "
            "Your debt relative to your income lowered your score by 19.25 points. "
            "The share of your credit limit you used lowered your score by 13.75 points.",
        )

    def test_empty_groups_do_not_invent_reasons(self):
        # Equivalence partitioning: the ranking contains no contributing factors.
        factors = {"top_positive": [], "top_negative": []}
        self.assertEqual(
            generate_score_summary(575, factors),
            "Your credit score is 575. No factors raised or lowered your score.",
        )

    def test_one_sided_rankings(self):
        # Equivalence partitioning: only gains or only losses, including new labels.
        for group, points, verb in (("top_positive", 1, "raised"), ("top_negative", -1, "lowered")):
            with self.subTest(group=group):
                factors = {"top_positive": [], "top_negative": []}
                factors[group] = [("credit_mix", points)]
                self.assertEqual(
                    generate_score_summary(600, factors),
                    f"Your credit score is 600. Your credit mix {verb} your score by 1 point.",
                )

    def test_invalid_score_and_ranking_classes(self):
        # Equivalence partitioning: invalid types, incomplete groups and unusable entries.
        valid = {"top_positive": [], "top_negative": []}
        for score in (True, "630", 630.0, None):
            with self.subTest(score=score), self.assertRaises(ValueError):
                generate_score_summary(score, valid)
        for factors in (None, [], {}, {"top_positive": []}, dict(valid, top_negative=())):
            with self.subTest(factors=factors), self.assertRaises(ValueError):
                generate_score_summary(630, factors)
        for item in ("bad", ("a",), (" ", 2), (1, 2), ("a", True), ("a", float("inf")),
                     ("a", float("nan")), ("a", "1"), ("a", -2), ("a", 0)):
            with self.subTest(item=item), self.assertRaises(ValueError):
                generate_score_summary(630, dict(valid, top_positive=[item]))
