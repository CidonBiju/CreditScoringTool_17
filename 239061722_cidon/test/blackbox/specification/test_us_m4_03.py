from copy import deepcopy
import unittest

from decision.risk_decision import requires_manual_review
from ... import manual_review_cases as cases
from ...validation_cases import loan


class TestManualReviewSpecification(unittest.TestCase):
    def test_review_reasons(self):
        samples = (
            ({}, []),
            ({"credit_score": 725, "risk_category": "Near Prime"}, []),
            ({"credit_score": 680, "risk_category": "Subprime"}, []),
            ({"credit_score": 550, "risk_category": "High Risk"}, [cases.HIGH]),
            ({"risk_category": None}, [cases.CATEGORY]),
            ({"metrics_profile": None}, [cases.PROFILE]),
            ({"metrics_profile": {}}, [cases.MISSING_UTIL]),
            ({"metrics_profile": cases.profile(overall_utilisation={})},
             [cases.MISSING_UTIL]),
            ({"metrics_profile": cases.profile(utilisation=None)}, [cases.UNKNOWN_UTIL]),
            ({"metrics_profile": cases.profile(utilisation=float("nan"))}, [cases.INVALID_UTIL]),
            ({"metrics_profile": cases.profile(utilisation=True)}, [cases.INVALID_UTIL]),
            ({"metrics_profile": cases.profile(utilisation="25")}, [cases.INVALID_UTIL]),
            ({"metrics_profile": cases.profile(overall_utilisation={"over_limit_accounts": 1})},
             [cases.MISSING_UTIL, cases.OVER_LIMIT]),
            ({"metrics_profile": cases.profile(overall_utilisation={"over_limit_accounts": -1})},
             [cases.MISSING_UTIL, cases.INVALID_COUNT]),
            ({"metrics_profile": cases.profile(utilisation=float("nan"), over_limit=1)},
             [cases.INVALID_UTIL, cases.OVER_LIMIT]),
            ({"metrics_profile": cases.profile(overall_utilisation={"utilisation": 0})}, []),
            ({"metrics_profile": cases.profile(over_limit=True)}, [cases.INVALID_COUNT]),
            ({"metrics_profile": cases.profile(over_limit=-1)}, [cases.INVALID_COUNT]),
            ({"metrics_profile": cases.profile(over_limit=2)}, [cases.OVER_LIMIT]),
            ({"metrics_profile": cases.profile(data_issues=[], thin_file=False)}, []),
            ({"credit_score": None, "loan_request": loan(amount=False),
              "risk_category": "Unrecognised", "metrics_profile": None},
             [cases.SCORE, cases.AMOUNT, cases.CATEGORY, cases.PROFILE]),
            ({"credit_score": 600, "risk_category": "High Risk",
              "loan_request": loan(amount=0),
              "metrics_profile": cases.profile(
                  utilisation=None, over_limit=1, thin_file=True,
                  data_issues=["income record missing"],
              )}, [cases.AMOUNT, cases.CUTOFF, cases.HIGH, cases.ISSUES, cases.THIN,
                   cases.UNKNOWN_UTIL, cases.OVER_LIMIT]),
        )
        for overrides, reasons in samples:
            with self.subTest(overrides=overrides):
                inputs = cases.application(**overrides)
                original = deepcopy(inputs)
                self.assertEqual(requires_manual_review(**inputs), (bool(reasons), reasons))
                self.assertEqual(repr(inputs), repr(original))
