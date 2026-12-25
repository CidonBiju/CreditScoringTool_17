"""#15: replay the manually solved branch flips in the concolic log."""

import unittest
from datetime import date
from unittest.mock import patch

from scoring.credit_scoring import check_score_drop_alert


class ConcolicAlerts(unittest.TestCase):
    def setUp(self):
        clock = patch("scoring.credit_scoring.date")
        clock.start().today.return_value = date(2026, 1, 15)
        self.addCleanup(clock.stop)
        self.new = {"month": "2026-01", "score": 630}
        self.old = {"month": "2025-12", "score": 651}

    def test_c1_flip_drop_then_interval(self):
        # Hold the calendar fixed and solve old - 630 <= 20 at equality.
        self.assertIn("21 points", check_score_drop_alert([self.new, self.old]))
        self.assertEqual(check_score_drop_alert([self.new, dict(self.old, score=650)]), "")
        # Restore 651. Change interval from 1 to 2, then 0.
        self.assertEqual(check_score_drop_alert([self.new, dict(self.old, month="2025-11")]), "")
        with self.assertRaisesRegex(ValueError, "unique"):
            check_score_drop_alert([self.new, dict(self.old, month="2026-01")])

    def test_c2_reverse_second_row_guards(self):
        self.assertIn("21 points", check_score_drop_alert([self.new, self.old]))
        for field, value, reason in (
            ("score", 851, "integer"), ("score", True, "integer"),
            ("month", "2026-02", "future"), ("month", "0000-12", "Year"),
            ("month", "2025-13", "YYYY-MM"), ("month", None, "YYYY-MM"),
        ):
            altered = dict(self.old, **{field: value})
            with self.subTest(altered=altered), self.assertRaisesRegex(ValueError, reason):
                check_score_drop_alert([self.new, altered])

    def test_c3_shorten_seed_then_negate_structure(self):
        self.assertIn("21 points", check_score_drop_alert([self.new, self.old]))
        self.assertEqual(check_score_drop_alert([self.new]), "")
        self.assertEqual(check_score_drop_alert([]), "")
        with self.assertRaisesRegex(ValueError, "dictionary"):
            check_score_drop_alert([None])
        with self.assertRaisesRegex(ValueError, "list"):
            check_score_drop_alert(None)
