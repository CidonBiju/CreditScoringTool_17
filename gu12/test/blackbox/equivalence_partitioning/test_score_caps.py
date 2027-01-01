"""#17 equivalence partitions for the four cause combinations and invalid data."""

import unittest
from copy import deepcopy

from gu12.test.score_cap_cases import PAYMENT, RECORD, profile
from scoring.credit_scoring import flag_score_caps


class CapPartitions(unittest.TestCase):
    def test_distinct_causes_and_stable_order(self):
        for events, severity, expected in (
            (0, 1, []), (2, 0, [PAYMENT]), (0, 3, [RECORD.format(3)]),
            (3, 4, [PAYMENT, RECORD.format(4)]),
        ):
            metrics = profile(events, severity)
            before = deepcopy(metrics)
            with self.subTest(events=events, severity=severity):
                self.assertEqual(flag_score_caps(metrics, 720), expected)
                self.assertEqual(metrics, before)

    def test_already_lower_score_needs_no_explanation(self):
        self.assertEqual(flag_score_caps(profile(2, 4), 510), [])

    def test_incomplete_profiles_do_not_imply_clean_history(self):
        for metrics in (None, [], {}, {"payment_history": None},
                        {"payment_history": {"severe_events": 1}},
                        {"payment_history": {}, "negative_records": {}},
                        {"payment_history": {"severe_events": 1}, "negative_records": {}}):
            with self.subTest(metrics=metrics), self.assertRaises(ValueError):
                flag_score_caps(metrics, 720)

    def test_wrong_types_are_not_coerced(self):
        for bad in (True, 3.0, "3", None):
            for metrics, score in ((profile(), bad), (profile(bad), 710), (profile(0, bad), 710)):
                with self.subTest(metrics=metrics, score=score), self.assertRaises(ValueError):
                    flag_score_caps(metrics, score)
