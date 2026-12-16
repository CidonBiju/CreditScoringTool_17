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
