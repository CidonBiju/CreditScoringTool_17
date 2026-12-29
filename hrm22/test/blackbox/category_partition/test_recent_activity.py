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


class TestRecentActivityCategoryPartition(unittest.TestCase):
    """Category partition tests for calculate_recent_credit_activity
    (US-M2-08).

    Test frames come from recent_activity.tsl in this folder.
    """

    # Equivalence partition: no searches and no accounts
    def test_empty(self):
        self.assertEqual(counts([]), ZERO)

    # Acceptance criterion 1: rate shopping grouped, soft ignored
    def test_criterion_one(self):
        searches = [search("2026-10-01"), search("2026-10-10"),
                    search("2026-10-15", "soft"), search("2026-03-01")]
        result = counts(searches)
        self.assertEqual(result["hard_searches_6m"], 1)
        self.assertEqual(result["hard_searches_12m"], 2)

    # Acceptance criterion 2: search over 12 months old ignored
    def test_criterion_two(self):
        self.assertEqual(counts([search("2025-09-01")]), ZERO)

    # Acceptance criterion 3: new account in last 6 months
    def test_criterion_three(self):
        self.assertEqual(counts([], [acc("2026-07-15")])["new_accounts_6m"],
                         1)

    # Acceptance criterion 4: unknown kind raises
    def test_unknown_kind(self):
        with self.assertRaises(ValueError):
            counts([search("2026-10-01", "medium")])

    # Acceptance criterion 4: future date raises
    def test_future_search(self):
        with self.assertRaises(ValueError):
            counts([search("2026-12-01")])

    # Category: soft search only
    def test_soft_only(self):
        self.assertEqual(counts([search("2026-10-01", "soft")]), ZERO)

    # Boundary value: exactly 6 months counts in both
    def test_six_months(self):
        self.assertEqual(counts([search("2026-05-01")]),
                         dict(ZERO, hard_searches_6m=1, hard_searches_12m=1))

    # Boundary value: 7 months counts in 12-month only
    def test_seven_months(self):
        self.assertEqual(counts([search("2026-04-01")]),
                         dict(ZERO, hard_searches_12m=1))

    # Boundary value: exactly 12 months still counted
    def test_twelve_months(self):
        self.assertEqual(counts([search("2025-11-01")])["hard_searches_12m"],
                         1)

    # Boundary value: 13 months ignored
    def test_thirteen_months(self):
        self.assertEqual(counts([search("2025-10-01")]), ZERO)

    # Boundary value: 14 days apart grouped
    def test_fourteen_days(self):
        self.assertEqual(counts([search("2026-10-01"), search("2026-10-15")])
                         ["hard_searches_6m"], 1)

    # Boundary value: 15 days apart counted twice
    def test_fifteen_days(self):
        self.assertEqual(counts([search("2026-10-01"), search("2026-10-16")])
                         ["hard_searches_6m"], 2)

    # Category: unsorted input is sorted first
    def test_unsorted(self):
        self.assertEqual(counts([search("2026-10-10"), search("2026-10-01")])
                         ["hard_searches_6m"], 1)

    # Category: accounts with None, old, recent and future dates
    def test_account_categories(self):
        accounts = [acc(None), acc("2026-04-01"), acc("2026-05-01"),
                    acc("2026-12-01")]
        self.assertEqual(counts([], accounts)["new_accounts_6m"], 1)


if __name__ == "__main__":
    unittest.main()
