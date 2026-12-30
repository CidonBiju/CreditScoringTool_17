"""#16 manual symbolic execution: concrete witnesses for the documented conditions."""

import unittest

from ingestion.credit_applicant import CreditApplicant
from scoring.credit_scoring import compare_with_age_bracket


class ComparisonPaths(unittest.TestCase):
    def test_p1_to_p3_invalid_request_prefixes(self):
        # Solve the first failed guard, keeping each earlier predicate true.
        for args, reason in [((851, 35, []), "score"), ((300, 121, []), "age"),
                             ((300, 35, {}), "all_applicants")]:
            with self.subTest(reason=reason), self.assertRaisesRegex(ValueError, reason):
                compare_with_age_bracket(*args)

    def test_p4_to_p10_invalid_member_prefixes(self):
        # Fix A=35. Reach history and key guards with 35 <= member age <= 44.
        invalid_history = CreditApplicant("A", "One", 35)
        invalid_history.score_history = {}  # The constructor converts an empty dict to a list.
        witnesses = [(None, "CreditApplicant"), (CreditApplicant("A", "One", 17), "applicant age"),
                     (invalid_history, "score_history"),
                     (CreditApplicant("A", "One", 35, score_history=[0]), "dictionary"),
                     (CreditApplicant("A", "One", 44, score_history=[{"score": 299}]), "latest score"),
                     (CreditApplicant("", "One", 44, score_history=[{"score": 300}]), "Missing")]
        for member, reason in witnesses:
            with self.subTest(reason=reason), self.assertRaisesRegex(ValueError, reason):
                compare_with_age_bracket(600, 35, [member])
        # P10 needs a previous iteration to make the ID a member of the seen set.
        first = CreditApplicant("A", "One", 35, score_history=[{"score": 600}])
        with self.assertRaisesRegex(ValueError, "Duplicate"):
            compare_with_age_bracket(600, 35, [first, first])

    def test_p11_to_p13_solve_count_and_difference(self):
        outside = CreditApplicant("B", "Other", 45, score_history=[{"score": 850}])
        empty = CreditApplicant("C", "Empty", 44)
        with self.assertRaisesRegex(ValueError, "No scores"):
            compare_with_age_bracket(600, 35, [outside, empty])
        # For S=600 and D=-10 with two scores, x+y=1220. Choose x=580, y=640.
        a = CreditApplicant("A", "One", 35, score_history=[{"score": 580}])
        b = CreditApplicant("D", "Two", 44, score_history=[{"score": 640}])
        self.assertEqual(compare_with_age_bracket(600, 35, [a])["difference"], 20.0)
        self.assertEqual(compare_with_age_bracket(600, 35, [a, empty, outside, b]),
                         {"age_bracket": "35-44", "bracket_average": 610.0, "difference": -10.0})
