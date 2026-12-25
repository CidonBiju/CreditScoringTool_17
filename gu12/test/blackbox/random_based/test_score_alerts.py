"""#15: repeatable score changes, calendar gaps and bad records."""

import random
import unittest
from datetime import date, timedelta

from scoring.credit_scoring import check_score_drop_alert


class RandomAlerts(unittest.TestCase):
    def test_monthly_changes_with_independent_calendar(self):
        rng = random.Random(1501)
        for case in range(250):
            recent = date(rng.randint(2001, 2025), rng.randint(1, 12), 1)
            prior = recent - timedelta(days=1)
            gap = rng.choice([False, False, True])
            if gap:
                prior = prior.replace(day=1) - timedelta(days=1)
            old, new = rng.randint(300, 850), rng.randint(300, 850)
            first, last = prior.strftime("%Y-%m"), recent.strftime("%Y-%m")
            history = [{"month": last, "score": new}, {"month": first, "score": old}]
            with self.subTest(case=case, history=history):
                result = check_score_drop_alert(history)
                if not gap and new < old - 20:
                    self.assertIn(f"by {old - new} points", result)
                    self.assertIn(f"from {old} ({first}) to {new} ({last})", result)
                else:
                    self.assertEqual(result, "")

    def test_short_histories(self):
        rng = random.Random(1502)
        for case in range(40):
            row = {"month": "2025-06", "score": rng.randint(300, 850)}
            with self.subTest(case=case):
                self.assertEqual(check_score_drop_alert(rng.choice([[], [row]])), "")

    def test_corrupt_records(self):
        rng = random.Random(1503)
        for case in range(100):
            row = {"month": "2025-06", "score": rng.randint(300, 850)}
            history = rng.choice([
                None, [row, False], [row, row.copy()], [dict(row, month="0000-11")],
                [dict(row, month="9999-01")], [dict(row, month="2025-13")],
                [dict(row, score=rng.choice([False, 299, 851, "600"]))],
            ])
            with self.subTest(case=case, history=history), self.assertRaises(ValueError):
                check_score_drop_alert(history)
