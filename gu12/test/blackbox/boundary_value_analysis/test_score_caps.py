"""#17 boundary values for score, trigger count and public-record severity."""

import unittest

from gu12.test.score_cap_cases import PAYMENT, RECORD, profile
from scoring.credit_scoring import flag_score_caps


class CapBoundaries(unittest.TestCase):
    def test_score_range_and_first_reduction(self):
        for score in (300, 301, 598, 599, 600, 601, 849, 850):
            with self.subTest(score=score):
                expected = [] if score <= 599 else [PAYMENT, RECORD.format(4)]
                self.assertEqual(flag_score_caps(profile(1, 4), score), expected)
        for score in (299, 851):
            with self.subTest(score=score), self.assertRaises(ValueError):
                flag_score_caps(profile(), score)

    def test_first_severe_event_and_severity_cutoff(self):
        for count in (0, 1, 2):
            for level in range(5):
                with self.subTest(count=count, level=level):
                    expected = [PAYMENT] if count else []
                    if level >= 3:
                        expected.append(RECORD.format(level))
                    self.assertEqual(flag_score_caps(profile(count, level), 600), expected)

    def test_invalid_metrics_even_at_cap(self):
        for metrics in (None, {}, {"payment_history": {}}, profile(-1), profile(0, -1), profile(0, 5)):
            with self.subTest(metrics=metrics), self.assertRaises(ValueError):
                flag_score_caps(metrics, 599)

    def test_minimum_required_sections(self):
        metrics = profile()
        self.assertEqual(flag_score_caps(metrics, 600), [])
        for section in metrics:
            incomplete = metrics.copy()
            del incomplete[section]
            with self.subTest(section=section), self.assertRaisesRegex(ValueError, section):
                flag_score_caps(incomplete, 600)
