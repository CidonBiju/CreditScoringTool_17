import unittest

from metrics.financial_metrics import calculate_recent_credit_activity

TODAY = "2026-11-01"
ZERO = {"hard_searches_6m": 0, "hard_searches_12m": 0, "new_accounts_6m": 0}


def search(when, kind="hard"):
    return {"date": when, "kind": kind}


def acc(opened):
    return {"id": "A1", "opened": opened}


def counts(searches, accounts=()):
    return calculate_recent_credit_activity(list(searches), list(accounts),
                                            TODAY)


class TestRecentActivityConditions(unittest.TestCase):
    """Condition tests for calculate_recent_credit_activity (US-M2-08)."""

    # Condition searched > today: True
    def test_future_true(self):
        with self.assertRaises(ValueError):
            counts([search("2026-11-02")])

    # Condition searched > today: False (same day)
    def test_future_false(self):
        self.assertEqual(counts([search(TODAY)])["hard_searches_6m"], 1)

    # Condition kind == soft: True
    def test_soft_true(self):
        self.assertEqual(counts([search("2026-10-01", "soft")]), ZERO)

    # Condition kind != hard: True
    def test_not_hard_true(self):
        with self.assertRaises(ValueError):
            counts([search("2026-10-01", "HARD")])

    # Condition kind != hard: False
    def test_not_hard_false(self):
        self.assertEqual(counts([search("2026-10-01")])["hard_searches_12m"],
                         1)

    # Condition months > 12: True
    def test_old_true(self):
        self.assertEqual(counts([search("2025-10-01")]), ZERO)

    # Condition months > 12: False
    def test_old_false(self):
        self.assertEqual(counts([search("2025-11-01")])["hard_searches_12m"],
                         1)

    # Compound condition previous is not None and gap <= 14:
    # False/- (first search)
    def test_no_previous(self):
        self.assertEqual(counts([search("2026-10-01")])["hard_searches_6m"],
                         1)

    # Compound condition: True/True (grouped)
    def test_previous_close(self):
        self.assertEqual(counts([search("2026-10-01"), search("2026-10-15")])
                         ["hard_searches_6m"], 1)

    # Compound condition: True/False (separate)
    def test_previous_far(self):
        self.assertEqual(counts([search("2026-10-01"), search("2026-10-16")])
                         ["hard_searches_6m"], 2)

    # Condition months <= 6: True and False
    def test_six_month_window(self):
        self.assertEqual(counts([search("2026-05-01")])["hard_searches_6m"],
                         1)
        self.assertEqual(counts([search("2026-04-01")])["hard_searches_6m"],
                         0)

    # Condition opened is None: True and False
    def test_opened_none(self):
        self.assertEqual(counts([], [acc(None)])["new_accounts_6m"], 0)
        self.assertEqual(counts([], [acc("2026-10-01")])["new_accounts_6m"],
                         1)

    # Compound condition 0 <= months <= 6: True/True, True/False,
    # False/-
    def test_account_window(self):
        self.assertEqual(counts([], [acc("2026-05-01")])["new_accounts_6m"],
                         1)
        self.assertEqual(counts([], [acc("2026-04-01")])["new_accounts_6m"],
                         0)
        self.assertEqual(counts([], [acc("2026-12-01")])["new_accounts_6m"],
                         0)


if __name__ == "__main__":
    unittest.main()
