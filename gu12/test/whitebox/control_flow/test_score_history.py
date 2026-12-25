"""#13: branch outcomes, loop counts and short-circuit guards."""

import unittest
from datetime import date
from unittest.mock import patch

from scoring.credit_scoring import format_score_history


class HistoryControlFlow(unittest.TestCase):
    def setUp(self):
        clock = patch("scoring.credit_scoring.date")
        clock.start().today.return_value = date(2024, 3, 31)
        self.addCleanup(clock.stop)
        self.march = {"month": "2024-03", "score": 310}

    def test_zero_one_and_multiple_iterations(self):
        self.assertEqual(format_score_history([]), "No scores in this period.")
        self.assertEqual(format_score_history([self.march], 1).splitlines()[1:], ["2024-03 | 310 | #"])
        history = [self.march, {"month": "2024-01", "score": 330},
                   {"month": "2023-12", "score": 760}]
        self.assertEqual(format_score_history(history, 3).splitlines()[1:], [
            "2024-01 | 330 | ###", "2024-02 | No score", "2024-03 | 310 | #"
        ])

    def test_entry_guards_and_short_circuits(self):
        for months in (None, 0, 13):
            with self.subTest(months=months), self.assertRaisesRegex(ValueError, "months"):
                format_score_history([], months)
        for history, reason in (({}, "list"), (["entry"], "dictionary"),
                                ([self.march, self.march], "unique")):
            with self.subTest(history=history), self.assertRaisesRegex(ValueError, reason):
                format_score_history(history)

    def test_field_guards_after_a_valid_record(self):
        for key, value, reason in (
            ("month", None, "YYYY-MM"), ("month", "2024-2", "YYYY-MM"),
            ("month", "0000-02", "Year"), ("month", "2024-04", "future"),
            ("score", True, "integer"), ("score", 299, "integer"), ("score", 851, "integer"),
        ):
            row = {"month": "2024-02", "score": 700}
            row[key] = value
            with self.subTest(row=row), self.assertRaisesRegex(ValueError, reason):
                format_score_history([self.march, row], 1)
