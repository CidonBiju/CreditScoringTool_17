"""#15: exercise both sides of the threshold, score and calendar limits."""

import unittest
from datetime import date
from unittest.mock import patch

from scoring.credit_scoring import check_score_drop_alert


class AlertBoundaries(unittest.TestCase):
    def setUp(self):
        clock = patch("scoring.credit_scoring.date")
        clock.start().today.return_value = date(2026, 1, 1)
        self.addCleanup(clock.stop)
        self.jan = {"month": "2026-01", "score": 630}
        self.dec = {"month": "2025-12", "score": 651}

    def test_drops_of_19_20_and_21_across_new_year(self):
        for previous in (649, 650):
            with self.subTest(previous=previous):
                self.assertEqual(check_score_drop_alert([self.jan, dict(self.dec, score=previous)]), "")
        self.assertEqual(check_score_drop_alert([self.jan, self.dec]), (
            "Your credit score dropped by 21 points from 651 (2025-12) to 630 (2026-01). "
            "Check your credit report for errors or unfamiliar activity."
        ))

    def test_score_limits_and_largest_change(self):
        for new, old, drop in ((300, 850, 550), (301, 849, 548), (300, 321, 21), (829, 850, 21)):
            with self.subTest(new=new, old=old):
                result = check_score_drop_alert([dict(self.jan, score=new), dict(self.dec, score=old)])
                self.assertIn(f"by {drop} points", result)
        for score in (299, 851, False, 300.0):
            with self.subTest(score=score), self.assertRaises(ValueError):
                check_score_drop_alert([dict(self.jan, score=score), self.dec])

    def test_zero_one_two_and_three_records(self):
        self.assertEqual(check_score_drop_alert([]), "")
        self.assertEqual(check_score_drop_alert([self.jan]), "")
        pair = [self.jan, self.dec]
        older = {"month": "2025-11", "score": 850}
        self.assertEqual(check_score_drop_alert(pair), check_score_drop_alert(pair + [older]))

    def test_two_month_gap_and_equal_months(self):
        self.assertEqual(check_score_drop_alert([self.jan, dict(self.dec, month="2025-11")]), "")
        with self.assertRaises(ValueError):
            check_score_drop_alert([self.dec, self.dec])

    def test_invalid_month_and_record_boundaries(self):
        for month in ("0000-12", "2025-00", "2025-13", "2026-02", "2025-12\n", None):
            with self.subTest(month=month), self.assertRaises(ValueError):
                check_score_drop_alert([dict(self.jan, month=month)])
        for history in (None, [None]):
            with self.subTest(history=history), self.assertRaises(ValueError):
                check_score_drop_alert(history)
