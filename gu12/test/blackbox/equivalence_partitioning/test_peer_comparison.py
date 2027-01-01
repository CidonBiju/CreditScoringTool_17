"""#16 equivalence partitioning: compare against a supplied population."""

import unittest
from copy import deepcopy

from ingestion.credit_applicant import CreditApplicant
from scoring.credit_scoring import compare_with_age_bracket


class PeerComparisonPartitions(unittest.TestCase):
    def test_above_equal_and_below_the_same_mean(self):
        # Only the newest result counts, even for a long history.
        group = [
            CreditApplicant("APP-01", "One", 25, score_history=[
                {"month": "2025-12", "score": 610}, {"month": "2025-11", "score": 400}]),
            CreditApplicant("APP-02", "Two", 34, score_history=[{"month": "2025-10", "score": 650}]),
            CreditApplicant("APP-03", "Three", 26),
            CreditApplicant("APP-04", "Four", 35, score_history=[{"month": "2025-12", "score": 850}]),
        ]
        before = deepcopy([vars(person) for person in group])
        for score, gap in ((685, 55.0), (630, 0.0), (600, -30.0)):
            with self.subTest(score=score):
                result = compare_with_age_bracket(score, 30, group)
                self.assertEqual(result, {"age_bracket": "25-34", "bracket_average": 630.0,
                                          "difference": gap})
                self.assertIs(type(result["bracket_average"]), float)
                self.assertIs(type(result["difference"]), float)
        self.assertEqual([vars(person) for person in group], before)

    def test_fractional_mean_and_order_independence(self):
        group = [CreditApplicant(f"APP-{i:02}", "Example", 70, score_history=[
            {"month": "2025-12", "score": value}]) for i, value in enumerate((600, 601, 601))]
        for records in (group, group[::-1]):
            self.assertEqual(compare_with_age_bracket(600, 70, records),
                             {"age_bracket": "65+", "bracket_average": 600.67, "difference": -0.67})

    def test_no_eligible_observations(self):
        other = CreditApplicant("APP-01", "Other", 40, score_history=[{"score": 580}])
        for group in ([], [other], [CreditApplicant("APP-02", "New", 23)]):
            with self.subTest(group=group), self.assertRaisesRegex(ValueError, "No scores"):
                compare_with_age_bracket(630, 22, group)

    def test_invalid_request(self):
        group = [CreditApplicant("APP-01", "One", 20, score_history=[{"score": 630}])]
        for score, age, records in ((False, 20, group), (630, 20.0, group), (630, 20, tuple(group))):
            with self.subTest(score=score, age=age, records=records), self.assertRaises(ValueError):
                compare_with_age_bracket(score, age, records)

    def test_malformed_records_are_distinct_from_missing_scores(self):
        valid = CreditApplicant("APP-01", "One", 22, score_history=[{"score": 630}])
        invalid = [None, CreditApplicant("APP-02", "Two", True)]
        # Model construction coerces iterables to lists. Exercise a malformed
        # history container independently of the malformed latest-entry cases.
        bad_container = CreditApplicant("APP-02", "Two", 20)
        bad_container.score_history = {}
        invalid.append(bad_container)
        for history in ("bad", [None], [{}], [{"score": 650.0}], [{"score": 851}]):
            invalid.append(CreditApplicant("APP-02", "Two", 20, score_history=history))
        for record in invalid:
            with self.subTest(record=record), self.assertRaises(ValueError):
                compare_with_age_bracket(630, 22, [valid, record])

    def test_ambiguous_identity_cannot_weight_the_mean_twice(self):
        first = CreditApplicant("APP-01", "One", 26, score_history=[{"score": 610}])
        for identifier in (" app-01 ", " ", None):
            second = CreditApplicant(identifier, "Two", 29, score_history=[{"score": 700}])
            with self.subTest(identifier=identifier), self.assertRaises(ValueError):
                compare_with_age_bracket(620, 29, [first, second])
