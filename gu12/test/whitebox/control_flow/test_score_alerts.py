"""#15: loop bounds, guard precedence and every post-loop exit."""

import unittest

from scoring.credit_scoring import check_score_drop_alert


class AlertControlFlow(unittest.TestCase):
    def setUp(self):
        self.new = {"month": "2025-03", "score": 600}
        self.old = {"month": "2025-02", "score": 630}

    def test_zero_one_two_and_bounded_iterations(self):
        self.assertEqual(check_score_drop_alert([]), "")
        self.assertEqual(check_score_drop_alert([self.new]), "")
        pair = [self.new, self.old]
        self.assertIn("30 points", check_score_drop_alert(pair))
        # The alert only examines the latest pair, even with a malformed older row.
        self.assertEqual(check_score_drop_alert(pair + [None]), check_score_drop_alert(pair))

    def test_short_circuit_and_error_exits(self):
        with self.assertRaisesRegex(ValueError, "list"):
            check_score_drop_alert({})
        for row, reason in (
            (42, "dictionary"), ({}, "YYYY-MM"), (dict(self.old, month="2025-2"), "YYYY-MM"),
            (dict(self.old, month="0000-02"), "Year"), (dict(self.old, month="9999-01"), "future"),
            (dict(self.old, score=True), "integer"), (dict(self.old, score=299), "integer"),
            (dict(self.old, score=851), "integer"),
        ):
            with self.subTest(row=row), self.assertRaisesRegex(ValueError, reason):
                check_score_drop_alert([self.new, row])

    def test_order_before_gap_and_threshold(self):
        with self.assertRaisesRegex(ValueError, "newest first"):
            check_score_drop_alert([self.old, self.new])
        self.assertEqual(check_score_drop_alert([self.new, dict(self.old, month="2025-01")]), "")
        self.assertEqual(check_score_drop_alert([self.new, dict(self.old, score=620)]), "")
        self.assertIn("21 points", check_score_drop_alert([self.new, dict(self.old, score=621)]))
