"""#13: representative histories and invalid input classes (unittest)."""

import unittest
from copy import deepcopy
from datetime import date
from unittest.mock import patch

from scoring.credit_scoring import format_score_history


class HistoryPartitions(unittest.TestCase):
    def setUp(self):
        clock = patch("scoring.credit_scoring.date", create=True)
        clock.start().today.return_value = date(2026, 2, 12)
        self.addCleanup(clock.stop)

    def test_complete_period_is_printed_oldest_first(self):
        history = [{"month": "2026-02", "score": 630}, {"month": "2026-01", "score": 651}]
        original = deepcopy(history)
        self.assertEqual(format_score_history(history, 2), (
            "Credit score history (each # = 10 points above 300)\n"
            "2026-01 | 651 | ###################################\n"
            "2026-02 | 630 | #################################"
        ))
        self.assertEqual(history, original)

    def test_gap_is_distinct_from_lowest_score(self):
        history = [{"month": "2026-02", "score": 300}, {"month": "2025-12", "score": 320}]
        self.assertEqual(format_score_history(history, 3).splitlines()[1:], [
            "2025-12 | 320 | ##", "2026-01 | No score", "2026-02 | 300 |"
        ])

    def test_empty_and_expired_histories(self):
        for history in ([], [{"month": "2024-06", "score": 710}]):
            with self.subTest(history=history):
                self.assertEqual(format_score_history(history), "No scores in this period.")

    def test_rejects_invalid_containers_and_missing_fields(self):
        for history in (None, {}, [None], [{}], [{"month": "2026-01"}], [{"score": 600}]):
            with self.subTest(history=history), self.assertRaises(ValueError):
                format_score_history(history)

    def test_rejects_non_integer_scores(self):
        for score in (False, 650.0, "650", None):
            with self.subTest(score=score), self.assertRaises(ValueError):
                format_score_history([{"month": "2026-01", "score": score}])

    def test_rejects_invalid_months(self):
        for month in (None, "2026-1", "2026/01", "2025-13", "0000-01", "2026-03"):
            with self.subTest(month=month), self.assertRaises(ValueError):
                format_score_history([{"month": month, "score": 600}])

    def test_rejects_duplicate_and_out_of_order_months(self):
        jan = {"month": "2026-01", "score": 610}
        feb = {"month": "2026-02", "score": 620}
        for history in ([jan, jan], [jan, feb]):
            with self.subTest(history=history), self.assertRaises(ValueError):
                format_score_history(history)

    def test_rejects_invalid_windows(self):
        for months in (True, 0, 13, "12", 1.5):
            with self.subTest(months=months), self.assertRaises(ValueError):
                format_score_history([], months)
