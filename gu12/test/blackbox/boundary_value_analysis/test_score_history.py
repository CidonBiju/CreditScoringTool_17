"""#13: window, calendar, score and bar boundaries."""

import unittest
from datetime import date
from unittest.mock import patch

from scoring.credit_scoring import format_score_history


class HistoryBoundaries(unittest.TestCase):
    def setUp(self):
        clock = patch("scoring.credit_scoring.date", create=True)
        clock.start().today.return_value = date(2026, 1, 1)
        self.addCleanup(clock.stop)
        self.jan = {"month": "2026-01", "score": 630}

    def test_default_window_includes_month_eleven_but_not_twelve_back(self):
        history = [self.jan, {"month": "2025-02", "score": 600},
                   {"month": "2025-01", "score": 590}]
        rows = format_score_history(history).splitlines()[1:]
        self.assertEqual(len(rows), 12)
        self.assertEqual(rows[0], "2025-02 | 600 | " + "#" * 30)
        self.assertEqual(rows[-1], "2026-01 | 630 | " + "#" * 33)
        self.assertEqual(sum("No score" in row for row in rows), 10)

    def test_window_limits(self):
        for months in (1, 2, 11, 12):
            with self.subTest(months=months):
                rows = format_score_history([self.jan], months).splitlines()[1:]
                self.assertEqual(len(rows), months)
        for months in (0, 13, False, 1.0):
            with self.subTest(months=months), self.assertRaises(ValueError):
                format_score_history([self.jan], months)

    def test_just_inside_and_outside_period(self):
        self.assertEqual(format_score_history([], 1), "No scores in this period.")
        dec = {"month": "2025-12", "score": 620}
        self.assertEqual(format_score_history([dec], 1), "No scores in this period.")
        self.assertTrue(format_score_history([dec], 2).endswith("2026-01 | No score"))

    def test_score_endpoints_and_bar_steps(self):
        for score, width in ((300, 0), (301, 0), (309, 0), (310, 1), (311, 1),
                             (849, 54), (850, 55)):
            with self.subTest(score=score):
                row = format_score_history([dict(self.jan, score=score)], 1).splitlines()[-1]
                self.assertEqual(row, (f"2026-01 | {score} | " + "#" * width).rstrip())
        for score in (299, 851, 850.0, True, None):
            with self.subTest(score=score), self.assertRaises(ValueError):
                format_score_history([dict(self.jan, score=score)])

    def test_bad_calendar_boundaries_and_record_shapes(self):
        for month in ("2025-00", "2025-13", "2026-02", "0000-12", "2026-01\n", 1):
            with self.subTest(month=month), self.assertRaises(ValueError):
                format_score_history([dict(self.jan, month=month)])
        for history in (None, [None], [self.jan, self.jan]):
            with self.subTest(history=history), self.assertRaises(ValueError):
                format_score_history(history)
