"""#17 replay of manually solved concolic traces, with one condition flipped per step."""

import unittest

from gu12.test.score_cap_cases import PAYMENT, RECORD, profile
from scoring.credit_scoring import flag_score_caps


class ConcolicCaps(unittest.TestCase):
    def test_negate_each_trigger_from_a_concrete_seed(self):
        # P7 -> P11 -> P9 -> P8 -> P10. Keep all validation predicates true.
        self.assertEqual(flag_score_caps(profile(1, 3), 599), [])
        self.assertEqual(flag_score_caps(profile(1, 3), 600), [PAYMENT, RECORD.format(3)])
        self.assertEqual(flag_score_caps(profile(1, 2), 600), [PAYMENT])
        self.assertEqual(flag_score_caps(profile(0, 2), 600), [])
        self.assertEqual(flag_score_caps(profile(0, 3), 600), [RECORD.format(3)])

    def test_backtrack_through_the_valid_prefix(self):
        # Start from P11 each time and negate the next earlier guard.
        for field, replacement in (("max_severity", -1), ("negative_records", None),
                                   ("severe_events", False), ("payment_history", []),
                                   ("metrics_profile", None), ("score", 299)):
            metrics, score = profile(1, 3), 600
            if field == "score":
                score = replacement
            elif field == "metrics_profile":
                metrics = replacement
            elif field == "max_severity":
                metrics["negative_records"][field] = replacement
            elif field == "severe_events":
                metrics["payment_history"][field] = replacement
            else:
                metrics[field] = replacement
            with self.subTest(field=field), self.assertRaisesRegex(ValueError, field):
                flag_score_caps(metrics, score)
