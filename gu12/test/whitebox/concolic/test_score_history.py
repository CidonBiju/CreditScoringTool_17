"""#13: replay manual concolic runs C1-C4 from the evidence table."""

import unittest
from datetime import date
from unittest.mock import patch

from scoring.credit_scoring import format_score_history


class ConcolicHistory(unittest.TestCase):
    def setUp(self):
        clock = patch("scoring.credit_scoring.date")
        clock.start().today.return_value = date(2026, 1, 15)
        self.addCleanup(clock.stop)
        self.dec = {"month": "2025-12", "score": 310}

    def test_c1_reverse_window_then_render_membership(self):
        # C-F = W-1. With W=2, December hits F and January is absent.
        rows = format_score_history([self.dec], 2).splitlines()[1:]
        self.assertEqual(rows, ["2025-12 | 310 | #", "2026-01 | No score"])
        # Solve I < F by decreasing W. Then restore W and fill January.
        self.assertEqual(format_score_history([self.dec], 1), "No scores in this period.")
        jan = {"month": "2026-01", "score": 320}
        full = format_score_history([jan, self.dec], 2).splitlines()[1:]
        self.assertEqual(full, ["2025-12 | 310 | #", "2026-01 | 320 | ##"])

    def test_c2_reverse_predecessor_then_future_check(self):
        jan = {"month": "2026-01", "score": 320}
        self.assertIn("2025-12 | 310", format_score_history([jan, self.dec], 2))
        # Move the second index from C-1 to C, then C+1.
        for month, reason in (("2026-01", "unique"), ("2026-02", "future")):
            with self.subTest(month=month), self.assertRaisesRegex(ValueError, reason):
                format_score_history([jan, dict(self.dec, month=month)], 2)

    def test_c3_reverse_score_then_calendar_guards(self):
        self.assertIn("310 | #", format_score_history([self.dec], 2))
        for key, value, reason in (("score", 299, "score"), ("score", 851, "score"),
                                   ("score", True, "score"), ("month", "0000-12", "Year"),
                                   ("month", "2025-13", "YYYY-MM"), ("month", None, "YYYY-MM")):
            with self.subTest(key=key, value=value), self.assertRaisesRegex(ValueError, reason):
                format_score_history([dict(self.dec, **{key: value})], 2)

    def test_c4_reverse_loop_entry_and_outer_guards(self):
        self.assertIn("310 | #", format_score_history([self.dec], 2))
        self.assertEqual(format_score_history([], 2), "No scores in this period.")
        for history, width, reason in (([None], 2, "dictionary"), (None, 2, "list"),
                                       ([self.dec], 0, "months"), ([self.dec], 13, "months"),
                                       ([self.dec], True, "months")):
            with self.subTest(history=history, width=width), self.assertRaisesRegex(ValueError, reason):
                format_score_history(history, width)
