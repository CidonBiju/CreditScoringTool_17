"""#16 control flow: early exits, loop skips, accumulation and final decision."""

import unittest

from ingestion.credit_applicant import CreditApplicant
from scoring.credit_scoring import compare_with_age_bracket


class ComparisonFlow(unittest.TestCase):
    def test_request_guards_precede_iteration(self):
        for args, reason in [((False, 24, []), "score"), ((710, 17, []), "age"),
                             ((710, 24, None), "all_applicants")]:
            with self.subTest(reason=reason), self.assertRaisesRegex(ValueError, reason):
                compare_with_age_bracket(*args)

    def test_loop_skips_and_accumulates(self):
        other = CreditApplicant("APP-01", "Other", 25, score_history=[None])
        new = CreditApplicant("APP-02", "Empty", 23)
        a = CreditApplicant("APP-03", "One", 24, score_history=[{"score": 610}])
        b = CreditApplicant("APP-04", "Two", 18, score_history=[{"score": 640}])
        for group in ([], [other], [new, other]):
            with self.assertRaisesRegex(ValueError, "No scores"):
                compare_with_age_bracket(630, 20, group)
        self.assertEqual(compare_with_age_bracket(630, 20, [other, a, new, b]),
                         {"age_bracket": "18-24", "bracket_average": 625.0, "difference": 5.0})

    def test_each_error_exit_after_one_valid_pass(self):
        first = CreditApplicant("APP-01", "First", 23, score_history=[{"score": 640}])
        cases = [("age", 121, "applicant age"), ("score_history", None, "score_history"),
                 ("score_history", [None], "dictionary"), ("score_history", [{}], "latest score"),
                 ("applicant_id", " ", "Missing"), ("applicant_id", "app-01", "Duplicate")]
        for field, value, reason in cases:
            bad = CreditApplicant("APP-02", "Second", 23, score_history=[{"score": 640}])
            setattr(bad, field, value)
            with self.subTest(field=field, value=value), self.assertRaisesRegex(ValueError, reason):
                compare_with_age_bracket(640, 23, [first, bad])
        with self.assertRaisesRegex(ValueError, "CreditApplicant"):
            compare_with_age_bracket(640, 23, [first, {}])
