import unittest

from scoring.credit_scoring import generate_score_summary


class TestSummaryBoundaries(unittest.TestCase):
    def test_score_endpoints_and_neighbours(self):
        # BVA: one below, on and one above both endpoints of the score scale.
        factors = {"top_positive": [], "top_negative": []}
        for score in (299, 851):
            with self.subTest(score=score), self.assertRaises(ValueError):
                generate_score_summary(score, factors)
        for score in (300, 301, 849, 850):
            with self.subTest(score=score):
                self.assertEqual(generate_score_summary(score, factors),
                                 f"Your credit score is {score}. No factors raised or lowered your score.")

    def test_factor_count_either_side_of_three(self):
        # BVA: the ranking limit is independent for each direction.
        for group, sign in (("top_positive", 1), ("top_negative", -1)):
            for count in (2, 3, 4):
                with self.subTest(group=group, count=count):
                    factors = {"top_positive": [], "top_negative": []}
                    factors[group] = [(name, sign * (4 - i)) for i, name in enumerate("abcd"[:count])]
                    if count == 4:
                        with self.assertRaises(ValueError):
                            generate_score_summary(575, factors)
                    else:
                        result = generate_score_summary(575, factors)
                        self.assertEqual(result.count("your score by"), count)
                        self.assertIn("Your a ", result)

    def test_smallest_displayed_amount_and_singular_unit(self):
        # BVA: zero, the 0.01 display threshold and the neighbours of one point.
        factors = {"top_positive": [], "top_negative": [("dti", -0.0)]}
        with self.assertRaises(ValueError):
            generate_score_summary(575, factors)
        for amount, text in ((0.001, "less than 0.01 points"), (0.01, "0.01 points"),
                             (0.02, "0.02 points"), (0.99, "0.99 points"),
                             (1, "1 point"), (1.01, "1.01 points")):
            with self.subTest(amount=amount):
                factors["top_negative"] = [("dti", -amount)]
                self.assertEqual(generate_score_summary(575, factors),
                                 "Your credit score is 575. Your debt relative to your income "
                                 f"lowered your score by {text}.")

    def test_decimal_ties_round_once_to_even_in_both_directions(self):
        for amount, expected in ((2.6949, "2.69"), (2.695, "2.70"), (2.6951, "2.70"),
                                 (0.385, "0.38"), (1.005, "1"), (1.015, "1.02")):
            with self.subTest(amount=amount):
                factors = {"top_positive": [("a", amount)], "top_negative": [("b", -amount)]}
                text = generate_score_summary(630, factors)
                unit = "point" if expected == "1" else "points"
                self.assertIn(f"raised your score by {expected} {unit}.", text)
                self.assertIn(f"lowered your score by {expected} {unit}.", text)
