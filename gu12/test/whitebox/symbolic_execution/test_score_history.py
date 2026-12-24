"""#13: concrete witnesses for the path constraints in the evidence table."""

import unittest
from datetime import date
from unittest.mock import patch

from scoring.credit_scoring import format_score_history


class SymbolicHistory(unittest.TestCase):
    def setUp(self):
        clock = patch("scoring.credit_scoring.date")
        clock.start().today.return_value = date(2026, 1, 15)
        self.addCleanup(clock.stop)
        self.january = {"month": "2026-01", "score": 320}

    def test_invalid_inputs_reach_their_first_failing_guard(self):
        # Each row satisfies the preceding guards and violates the named one.
        cases = [
            ("P1", 13, [], "months"),
            ("P2", 1, None, "list"),
            ("P3", 1, [42], "dictionary"),
            ("P4", 1, [{"month": "2026-00"}], "YYYY-MM"),
            ("P5", 1, [{"month": "0000-01"}], "Year"),
            ("P6", 1, [{"month": "2026-02"}], "future"),
            ("P7", 1, [self.january, self.january], "unique"),
            ("P8", 1, [dict(self.january, score=851)], "score"),
        ]
        for path, months, history, reason in cases:
            with self.subTest(path=path), self.assertRaisesRegex(ValueError, reason):
                format_score_history(history, months)

    def test_window_membership_and_render_paths(self):
        # C=24312, W=2, F=24311. November is F-1 and December is F.
        nov = {"month": "2025-11", "score": 740}
        dec = {"month": "2025-12", "score": 310}
        for history in ([], [nov]):  # P9: no retained records
            self.assertEqual(format_score_history(history, 2), "No scores in this period.")
        rows = format_score_history([self.january, dec, nov], 2).splitlines()[1:]
        self.assertEqual(rows, ["2025-12 | 310 | #", "2026-01 | 320 | ##"])  # P10
        sparse = format_score_history([self.january, nov], 2).splitlines()[1:]
        self.assertEqual(sparse, ["2025-12 | No score", "2026-01 | 320 | ##"])  # P11
