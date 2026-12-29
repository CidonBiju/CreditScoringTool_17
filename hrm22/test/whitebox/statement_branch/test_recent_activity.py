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


class TestRecentActivityStatementBranch(unittest.TestCase):
    """Minimal test set giving 100% statement and branch coverage of
    calculate_recent_credit_activity (US-M2-08)."""

    # Branches: soft, old, grouped, 12-month only, 6-month, and every
    # account branch in one run
    def test_every_branch(self):
        searches = [search("2026-10-15", "soft"), search("2025-01-01"),
                    search("2026-03-01"), search("2026-10-01"),
                    search("2026-10-10")]
        accounts = [acc(None), acc("2026-07-15"), acc("2024-01-01")]
        self.assertEqual(counts(searches, accounts),
                         {"hard_searches_6m": 1, "hard_searches_12m": 2,
                          "new_accounts_6m": 1})

    # Branch: future date raises
    def test_future(self):
        with self.assertRaises(ValueError):
            counts([search("2027-01-01")])

    # Branch: unknown kind raises
    def test_unknown(self):
        with self.assertRaises(ValueError):
            counts([search("2026-10-01", "medium")])


if __name__ == "__main__":
    unittest.main()
