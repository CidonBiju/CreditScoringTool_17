import unittest

from decision.risk_decision import requires_manual_review
from ... import manual_review_cases as cases
from ...validation_cases import loan


class TestManualReviewSymbolic(unittest.TestCase):
    def test_concrete_solutions(self):
        # S is score, C category, M profile, U utilisation and N count.
        # Unmentioned predicates follow the baseline in the symbolic tree.
        samples = (
            ("S is int and in cutoffs; C is High Risk; M is not dict",
             {"credit_score": 600, "risk_category": "High Risk", "metrics_profile": []},
             [cases.CUTOFF, cases.HIGH, cases.PROFILE]),
            ("S is not int; C absent; U mapping lacks key; M has issues",
             {"credit_score": None, "risk_category": None,
              "metrics_profile": cases.profile(overall_utilisation={}, data_issues=["gap"])},
             [cases.SCORE, cases.CATEGORY, cases.ISSUES, cases.MISSING_UTIL]),
            ("U is None; N is int and N < 0; M thin_file is True",
             {"metrics_profile": cases.profile(utilisation=None, over_limit=-1, thin_file=True)},
             [cases.THIN, cases.UNKNOWN_UTIL, cases.INVALID_COUNT]),
            ("A=0; U is known; N is int and N > 0",
             {"loan_request": loan(amount=0), "metrics_profile": cases.profile(over_limit=2)},
             [cases.AMOUNT, cases.OVER_LIMIT]),
            ("U key missing; N is int and N > 0",
             {"metrics_profile": cases.profile(overall_utilisation={"over_limit_accounts": 1})},
             [cases.MISSING_UTIL, cases.OVER_LIMIT]),
            ("U numeric and above 100; N is int and N = 0",
             {"metrics_profile": cases.profile(utilisation=101)}, [cases.INVALID_UTIL]),
            ("All baseline predicates", {}, []),
        )
        for constraints, overrides, reasons in samples:
            with self.subTest(constraints=constraints):
                result = requires_manual_review(**cases.application(**overrides))
                self.assertEqual(result, (bool(reasons), reasons))
