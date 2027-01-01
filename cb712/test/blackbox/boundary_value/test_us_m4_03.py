import math
import unittest

from decision.risk_decision import requires_manual_review
from ... import manual_review_cases as cases


class TestManualReviewBoundaries(unittest.TestCase):
    def test_score_boundaries(self):
        samples = (
            (299, "High Risk", [cases.SCORE, cases.HIGH]),
            (300, "High Risk", [cases.HIGH]), (301, "High Risk", [cases.HIGH]),
            (599, "High Risk", [cases.HIGH]),
            (600, "Subprime", [cases.CUTOFF]), (601, "Subprime", []),
            (649, "Subprime", []), (650, "Subprime", [cases.CUTOFF]),
            (651, "Subprime", []), (699, "Subprime", []),
            (700, "Prime", [cases.CUTOFF]), (701, "Prime", []),
            (849, "Prime", []), (850, "Prime", []), (851, "Prime", [cases.SCORE]),
        )
        for score, category, reasons in samples:
            with self.subTest(score=score):
                inputs = cases.application(credit_score=score, risk_category=category)
                self.assertEqual(requires_manual_review(**inputs), (bool(reasons), reasons))

    def test_account_count_boundary(self):
        for count, reasons in ((-1, [cases.INVALID_COUNT]), (0, []), (1, [cases.OVER_LIMIT])):
            with self.subTest(count=count):
                inputs = cases.application(metrics_profile=cases.profile(over_limit=count))
                self.assertEqual(requires_manual_review(**inputs), (bool(reasons), reasons))

    def test_utilisation_bounds(self):
        for value, reasons in (
            (math.nextafter(0, -math.inf), [cases.INVALID_UTIL]),
            (0, []), (math.nextafter(0, math.inf), []),
            (math.nextafter(100, 0), []), (100, []),
            (math.nextafter(100, math.inf), [cases.INVALID_UTIL]),
            (-math.inf, [cases.INVALID_UTIL]), (math.inf, [cases.INVALID_UTIL]),
            (None, [cases.UNKNOWN_UTIL]),
        ):
            with self.subTest(value=value):
                inputs = cases.application(metrics_profile=cases.profile(utilisation=value))
                self.assertEqual(requires_manual_review(**inputs), (bool(reasons), reasons))
