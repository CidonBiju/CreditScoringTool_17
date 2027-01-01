"""#17 concrete witnesses for the symbolic paths in the #17 evidence table."""

import unittest

from gu12.test.score_cap_cases import PAYMENT, RECORD, profile
from scoring.credit_scoring import flag_score_caps


class SymbolicCaps(unittest.TestCase):
    def test_p1_to_p6_validation_prefixes(self):
        # Each row satisfies the previous guards and falsifies the next one.
        for path, score, metrics, field in (
            (1, 851, profile(), "score"), (2, 600, [], "metrics_profile"),
            (3, 600, {}, "payment_history"), (4, 600, profile(-1), "severe_events"),
            (5, 600, {"payment_history": {"severe_events": 0}}, "negative_records"),
            (6, 600, profile(0, 5), "max_severity"),
        ):
            with self.subTest(path=path), self.assertRaisesRegex(ValueError, field):
                flag_score_caps(metrics, score)

    def test_p7_to_p11_score_and_reason_constraints(self):
        # Smallest integer solutions for S > 599, E > 0 and R >= 3 are 600, 1 and 3.
        for path, score, events, level, expected in (
            (7, 599, 1, 3, []), (8, 600, 0, 2, []),
            (9, 600, 1, 2, [PAYMENT]), (10, 600, 0, 3, [RECORD.format(3)]),
            (11, 600, 1, 3, [PAYMENT, RECORD.format(3)]),
        ):
            with self.subTest(path=path):
                self.assertEqual(flag_score_caps(profile(events, level), score), expected)
