"""#17 control flow through validation exits, early return and both appends."""

import unittest

from gu12.test.score_cap_cases import PAYMENT, RECORD, profile
from scoring.credit_scoring import flag_score_caps


class CapControlFlow(unittest.TestCase):
    def test_first_invalid_guard_wins(self):
        for score, metrics, field in (
            (False, None, "score"), (700, None, "metrics_profile"),
            (700, {}, "payment_history"), (700, {"payment_history": {}}, "severe_events"),
            (700, {"payment_history": {"severe_events": 1}}, "negative_records"),
            (599, profile(1, 5), "max_severity"),
        ):
            with self.subTest(field=field), self.assertRaisesRegex(ValueError, field):
                flag_score_caps(metrics, score)

    def test_early_return_and_independent_appends(self):
        self.assertEqual(flag_score_caps(profile(1, 4), 599), [])
        self.assertEqual(flag_score_caps(profile(), 600), [])
        self.assertEqual(flag_score_caps(profile(2), 600), [PAYMENT])
        self.assertEqual(flag_score_caps(profile(0, 3), 600), [RECORD.format(3)])
        self.assertEqual(flag_score_caps(profile(1, 4), 600), [PAYMENT, RECORD.format(4)])
