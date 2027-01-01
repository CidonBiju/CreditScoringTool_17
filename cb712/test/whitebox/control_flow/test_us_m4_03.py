import unittest

from decision.risk_decision import requires_manual_review
from ... import manual_review_cases as cases


class TestManualReviewBasis(unittest.TestCase):
    def test_independent_paths(self):
        samples = (
            ({}, []),
            ({"credit_score": 700.0}, [cases.SCORE]),
            ({"credit_score": 700}, [cases.CUTOFF]),
            ({"risk_category": None}, [cases.CATEGORY]),
            ({"risk_category": "High Risk"}, [cases.HIGH]),
            ({"metrics_profile": None}, [cases.PROFILE]),
            ({"metrics_profile": cases.profile(data_issues=["incomplete"])}, [cases.ISSUES]),
            ({"metrics_profile": cases.profile(thin_file=True)}, [cases.THIN]),
            ({"metrics_profile": cases.profile(overall_utilisation=None)}, [cases.MISSING_UTIL]),
            ({"metrics_profile": cases.profile(overall_utilisation={})}, [cases.MISSING_UTIL]),
            ({"metrics_profile": cases.profile(utilisation=None)}, [cases.UNKNOWN_UTIL]),
            ({"metrics_profile": cases.profile(utilisation=True)}, [cases.INVALID_UTIL]),
            ({"metrics_profile": cases.profile(utilisation=-1)}, [cases.INVALID_UTIL]),
            ({"metrics_profile": cases.profile(utilisation=101)}, [cases.INVALID_UTIL]),
            ({"metrics_profile": cases.profile(over_limit=True)}, [cases.INVALID_COUNT]),
            ({"metrics_profile": cases.profile(over_limit=-1)}, [cases.INVALID_COUNT]),
            ({"metrics_profile": cases.profile(over_limit=1)}, [cases.OVER_LIMIT]),
        )
        for path, (overrides, reasons) in enumerate(samples, 1):
            with self.subTest(path=path):
                result = requires_manual_review(**cases.application(**overrides))
                self.assertEqual(result, (bool(reasons), reasons))
