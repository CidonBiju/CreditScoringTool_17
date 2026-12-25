"""#16 concolic replay: negate one observed condition, solve and run again."""

import unittest
from copy import deepcopy

from ingestion.credit_applicant import CreditApplicant
from scoring.credit_scoring import compare_with_age_bracket


class ComparisonConcolic(unittest.TestCase):
    def test_negate_request_guards_from_a_valid_seed(self):
        seed = [CreditApplicant("A", "One", 34, score_history=[{"score": 650}])]
        self.assertEqual(compare_with_age_bracket(630, 34, seed)["difference"], -20.0)
        for args, reason in [((299, 34, seed), "score"), ((630, 17, seed), "age"),
                             ((630, 34, tuple(seed)), "all_applicants"), ((630, 34, [0]), "CreditApplicant")]:
            with self.subTest(reason=reason), self.assertRaisesRegex(ValueError, reason):
                compare_with_age_bracket(*args)

    def test_negate_membership_then_history_and_id_checks(self):
        a = CreditApplicant("A", "One", 34, score_history=[{"score": 650}])
        b = CreditApplicant("B", "Two", 35, score_history=[{"score": 590}])
        # 35 is outside. Solve age < 35 with 34, then negate the non-empty guard.
        self.assertEqual(compare_with_age_bracket(630, 34, [a, b])["difference"], -20.0)
        b.age = 34
        self.assertEqual(compare_with_age_bracket(630, 34, [a, b])["difference"], 10.0)
        empty = deepcopy(b)
        empty.score_history = []
        self.assertEqual(compare_with_age_bracket(630, 34, [a, empty])["difference"], -20.0)
        with self.assertRaisesRegex(ValueError, "No scores"):
            compare_with_age_bracket(630, 34, [empty])

        # Restart from the two-member trace so each mutation retains its valid prefix.
        for field, value, reason in [("age", 121, "applicant age"), ("score_history", {}, "score_history"),
                                     ("score_history", [False], "dictionary"),
                                     ("score_history", [{"score": 851}], "latest score"),
                                     ("applicant_id", None, "Missing"), ("applicant_id", " a ", "Duplicate")]:
            changed = deepcopy(b)
            setattr(changed, field, value)
            with self.subTest(reason=reason), self.assertRaisesRegex(ValueError, reason):
                compare_with_age_bracket(630, 34, [a, changed])
