"""#16 boundary values for age bands, valid scores and rounding."""

import unittest

from ingestion.credit_applicant import CreditApplicant
from scoring.credit_scoring import compare_with_age_bracket


class PeerComparisonBoundaries(unittest.TestCase):
    def test_both_ends_of_each_band_and_neighbours(self):
        for low, high, label in ((18, 24, "18-24"), (25, 34, "25-34"), (35, 44, "35-44"),
                                 (45, 54, "45-54"), (55, 64, "55-64"), (65, 120, "65+")):
            group = [CreditApplicant("APP-01", "Low", low, score_history=[{"score": 300}]),
                     CreditApplicant("APP-02", "High", high, score_history=[{"score": 850}])]
            for age in (low - 1, high + 1):
                if 18 <= age <= 120:
                    group.append(CreditApplicant(f"APP-{age}", "Outside", age,
                                                 score_history=[{"score": 800}]))
            for age in (low, low + 1, high - 1, high):
                for score in (300, 301, 849, 850):
                    with self.subTest(age=age, score=score):
                        self.assertEqual(compare_with_age_bracket(score, age, group),
                                         {"age_bracket": label, "bracket_average": 575.0,
                                          "difference": score - 575.0})

    def test_invalid_values_just_outside_limits(self):
        good = CreditApplicant("APP-01", "One", 18, score_history=[{"score": 300}])
        for score, age in ((299, 18), (851, 18), (300, 17), (300, 121)):
            with self.subTest(score=score, age=age):
                with self.assertRaises(ValueError):
                    compare_with_age_bracket(score, age, [good])
                bad = CreditApplicant("APP-02", "Two", age, score_history=[{"score": score}])
                with self.assertRaises(ValueError):
                    compare_with_age_bracket(300, 18, [good, bad])

    def test_zero_one_and_two_observations(self):
        first = CreditApplicant("APP-01", "One", 65, score_history=[{"score": 300}])
        second = CreditApplicant("APP-02", "Two", 120, score_history=[{"score": 301}])
        with self.assertRaisesRegex(ValueError, "No scores"):
            compare_with_age_bracket(850, 65, [])
        self.assertEqual(compare_with_age_bracket(850, 65, [first])["difference"], 550.0)
        self.assertEqual(compare_with_age_bracket(850, 65, [first, second])["difference"], 549.5)

    def test_exact_half_cent_of_a_point_rounds_to_even(self):
        # 600 + 1/8 = 600.125 and 600 + 3/8 = 600.375.
        for extra, mean in ((1, 600.12), (3, 600.38)):
            group = [CreditApplicant(f"APP-{i:02}", "Example", 40,
                                     score_history=[{"score": 600 + (i < extra)}]) for i in range(8)]
            self.assertEqual(compare_with_age_bracket(600, 40, group),
                             {"age_bracket": "35-44", "bracket_average": mean,
                              "difference": round(600 - mean, 2)})

    def test_first_record_and_first_missing_fields(self):
        # Contrast a missing list, zero records, a missing first row and an empty score field.
        good = CreditApplicant("APP-01", "One", 18, score_history=[{"score": 300}])
        empty = CreditApplicant("APP-02", "Two", 18)
        self.assertEqual(compare_with_age_bracket(300, 18, [empty, good])["difference"], 0.0)
        for group in (None, [None], [CreditApplicant("", "Two", 18, score_history=[{"score": 300}])],
                      [good, good]):
            with self.subTest(group=group), self.assertRaises(ValueError):
                compare_with_age_bracket(300, 18, group)
        for history in (None, [None], [{}]):
            empty.score_history = history
            with self.subTest(history=history), self.assertRaises(ValueError):
                compare_with_age_bracket(300, 18, [good, empty])
