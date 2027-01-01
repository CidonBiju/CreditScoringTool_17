import unittest

from decision.risk_decision import requires_manual_review
from ... import manual_review_cases as cases
from ...manual_review_trace import capture


class TestManualReviewConcolic(unittest.TestCase):
    def test_negate_seed_constraints(self):
        seed = cases.application()
        result, _, (seed_path,) = capture(lambda: requires_manual_review(**seed))
        self.assertEqual(result, (False, []))
        solutions = (
            ({"credit_score": 700.0}, cases.SCORE),
            ({"credit_score": 700}, cases.CUTOFF),
            ({"risk_category": "Other"}, cases.CATEGORY),
            ({"risk_category": "High Risk"}, cases.HIGH),
            ({"metrics_profile": None}, cases.PROFILE),
            ({"metrics_profile": cases.profile(data_issues=["gap"])}, cases.ISSUES),
            ({"metrics_profile": cases.profile(thin_file=True)}, cases.THIN),
            ({"metrics_profile": cases.profile(overall_utilisation=[])}, cases.MISSING_UTIL),
            ({"metrics_profile": cases.profile(overall_utilisation={})}, cases.MISSING_UTIL),
            ({"metrics_profile": cases.profile(utilisation=None)}, cases.UNKNOWN_UTIL),
            ({"metrics_profile": cases.profile(utilisation=True)}, cases.INVALID_UTIL),
            ({"metrics_profile": cases.profile(utilisation=-1)}, cases.INVALID_UTIL),
            ({"metrics_profile": cases.profile(utilisation=101)}, cases.INVALID_UTIL),
            ({"metrics_profile": cases.profile(over_limit=True)}, cases.INVALID_COUNT),
            ({"metrics_profile": cases.profile(over_limit=-1)}, cases.INVALID_COUNT),
            ({"metrics_profile": cases.profile(over_limit=1)}, cases.OVER_LIMIT),
        )
        self.assertEqual([n for n, _ in seed_path], list(range(1, len(solutions) + 1)))
        explored = set(seed_path)
        for index, ((predicate, outcome), (overrides, reason)) in enumerate(
            zip(seed_path, solutions)
        ):
            with self.subTest(predicate=predicate):
                candidate = {**seed, **overrides}
                result, _, (path,) = capture(lambda: requires_manual_review(**candidate))
                opposite = (predicate, "next" if outcome == "jump" else "jump")
                self.assertEqual(result, (True, [reason]))
                self.assertEqual(path[:index], seed_path[:index])
                self.assertEqual(path[index], opposite)
                self.assertNotIn(opposite, explored)
                explored.update(path)
