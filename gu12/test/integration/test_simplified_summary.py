import unittest

from scoring.credit_scoring import apply_weighting_profile, generate_score_summary, rank_score_factors


class TestScoreExplanation(unittest.TestCase):
    def test_both_profiles_from_metrics_to_applicant_text(self):
        # Integration: real #14 scores and #11 rankings feed #19 without a menu or mock.
        metrics = {"payment_history": {"consistency_score": 90}, "dti": 60,
                   "overall_utilisation": {"utilisation": 60}}
        for profile, score, gain, debt, usage in (
            ("Conservative", 630, 88, 19.25, 13.75),
            ("High Risk", 685, 132, 13.75, 8.25),
        ):
            with self.subTest(profile=profile):
                result = apply_weighting_profile(metrics, profile)
                self.assertEqual((result["profile"], result["score"]), (profile, score))
                ranked = rank_score_factors(result["score_breakdown"])
                self.assertEqual(
                    generate_score_summary(result["score"], ranked),
                    f"Your credit score is {score}. Your payment history raised your score by {gain} points. "
                    f"Your debt relative to your income lowered your score by {debt} points. "
                    f"The share of your credit limit you used lowered your score by {usage} points.",
                )

    def test_only_the_ranked_factors_explain_the_supplied_score(self):
        # Integration: #11 omits zeros and the fourth gain. #19 must not recompute the score.
        ranked = rank_score_factors({"a": 1, "b": 4, "c": 3, "d": 2, "e": 0})
        self.assertEqual(
            generate_score_summary(585, ranked),
            "Your credit score is 585. Your b raised your score by 4 points. "
            "Your c raised your score by 3 points. Your d raised your score by 2 points.",
        )

    def test_round_contribution_for_display_only(self):
        metrics = {"payment_history": {"consistency_score": 90}, "dti": 51.4,
                   "overall_utilisation": {"utilisation": 60}}
        result = apply_weighting_profile(metrics, "Conservative")
        self.assertEqual(result["score"], 647)
        ranked = rank_score_factors(result["score_breakdown"])
        text = generate_score_summary(result["score"], ranked)
        self.assertIn("Your debt relative to your income lowered your score by 2.70 points.", text)
        self.assertEqual(result["score_breakdown"]["dti"], -2.695)
