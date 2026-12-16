import unittest

from scoring.credit_scoring import generate_score_summary


class TestConcolicSummary(unittest.TestCase):
    def test_reverse_amount_and_sign(self):
        # Concolic: keep group and name fixed. P3 -> P2 -> P1 -> E7.
        data = {"top_positive": [], "top_negative": [("dti", -2.0)]}
        prefix = "Your credit score is 600. Your debt relative to your income lowered your score by "
        self.assertEqual(generate_score_summary(600, data), prefix + "2 points.")
        data["top_negative"][0] = ("dti", -1.0)
        self.assertEqual(generate_score_summary(600, data), prefix + "1 point.")
        data["top_negative"][0] = ("dti", -0.005)
        self.assertEqual(generate_score_summary(600, data), prefix + "less than 0.01 points.")
        data["top_negative"][0] = ("dti", 0.0)
        with self.assertRaisesRegex(ValueError, "Incorrect sign for top_negative"):
            generate_score_summary(600, data)

    def test_reverse_entry_guards(self):
        # Concolic: restart at the positive seed and negate one earlier condition per run.
        data = {"top_positive": [("x", 3.0)], "top_negative": []}
        self.assertEqual(generate_score_summary(600, data),
                         "Your credit score is 600. Your x raised your score by 3 points.")
        for entry, reason in ((("x", float("inf")), "finite"), ((" ", 3.0), "non-blank"),
                              (("x",), "pair")):
            with self.subTest(entry=entry), self.assertRaisesRegex(ValueError, reason):
                generate_score_summary(600, dict(data, top_positive=[entry]))

    def test_reverse_list_and_score_constraints(self):
        # Concolic: start at the lowest valid score with empty groups, then cross each guard.
        data = {"top_positive": [], "top_negative": []}
        self.assertIn("No factors", generate_score_summary(300, data))
        with self.assertRaisesRegex(ValueError, "top_positive must"):
            generate_score_summary(300, dict(data, top_positive=None))
        with self.assertRaisesRegex(ValueError, "dictionary"):
            generate_score_summary(300, None)
        with self.assertRaisesRegex(ValueError, "score must"):
            generate_score_summary(299, data)
