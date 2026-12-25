"""#15: concrete witnesses for symbolic paths P1-P11 in the evidence."""

import unittest
from datetime import date
from unittest.mock import patch

from scoring.credit_scoring import check_score_drop_alert


class SymbolicAlerts(unittest.TestCase):
    def setUp(self):
        clock = patch("scoring.credit_scoring.date")
        clock.start().today.return_value = date(2026, 1, 15)
        self.addCleanup(clock.stop)
        self.jan = {"month": "2026-01", "score": 630}
        self.dec = {"month": "2025-12", "score": 651}

    def test_first_unsatisfied_predicate(self):
        # Earlier guards pass. P8 needs two valid entries with interval <= 0.
        for path, history, reason in (
            ("P1", None, "list"), ("P2", [42], "dictionary"),
            ("P3", [dict(self.jan, month="2026-13")], "YYYY-MM"),
            ("P4", [dict(self.jan, month="0000-01")], "Year"),
            ("P5", [dict(self.jan, month="2026-02")], "future"),
            ("P6", [self.jan, dict(self.dec, score=851)], "integer"),
            ("P8", [self.jan, self.jan], "unique"),
        ):
            with self.subTest(path=path), self.assertRaisesRegex(ValueError, reason):
                check_score_drop_alert(history)

    def test_no_alert_witnesses(self):
        for path, history in (
            ("P7", [self.jan]),
            ("P9", [self.jan, dict(self.dec, month="2025-11")]),
            ("P10", [self.jan, dict(self.dec, score=650)]),
        ):
            with self.subTest(path=path):
                self.assertEqual(check_score_drop_alert(history), "")

    def test_minimum_alert_witness(self):
        # P11: January index 24312, December 24311. With new=630, old >= 651.
        self.assertEqual(check_score_drop_alert([self.jan, self.dec]), (
            "Your credit score dropped by 21 points from 651 (2025-12) to 630 (2026-01). "
            "Check your credit report for errors or unfamiliar activity."
        ))
