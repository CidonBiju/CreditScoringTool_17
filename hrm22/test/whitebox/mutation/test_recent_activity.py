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


class TestRecentActivityMutation(unittest.TestCase):
    """Tests written to kill mutants of calculate_recent_credit_activity
    (US-M2-08)."""

    # Kills ROR mutant: searched > today -> searched >= today
    def test_today_allowed(self):
        self.assertEqual(counts([search(TODAY)])["hard_searches_6m"], 1)

    # Kills ROR mutant: searched > today -> searched < today
    def test_future_raises(self):
        with self.assertRaises(ValueError):
            counts([search("2026-11-02")])

    # Kills SVR mutant: continue for soft removed
    def test_soft_skipped(self):
        self.assertEqual(counts([search("2026-10-01", "soft")]), ZERO)

    # Kills SVR mutant: raise for unknown kind removed
    def test_unknown_raises(self):
        with self.assertRaises(ValueError):
            counts([search("2026-10-01", "medium")])

    # Kills ROR mutant: months > 12 -> months >= 12
    def test_twelve_months_counted(self):
        self.assertEqual(counts([search("2025-11-01")])["hard_searches_12m"],
                         1)

    # Kills CRP mutant: 12 -> 13
    def test_thirteen_months_ignored(self):
        self.assertEqual(counts([search("2025-10-01")]), ZERO)

    # Kills ROR mutant: days <= 14 -> days < 14
    def test_fourteen_days_grouped(self):
        self.assertEqual(counts([search("2026-10-01"), search("2026-10-15")])
                         ["hard_searches_12m"], 1)

    # Kills CRP mutant: 14 -> 15
    def test_fifteen_days_separate(self):
        self.assertEqual(counts([search("2026-10-01"), search("2026-10-16")])
                         ["hard_searches_12m"], 2)

    # Kills SVR mutant: previous = searched removed
    def test_previous_recorded(self):
        self.assertEqual(counts([search("2026-10-01"), search("2026-10-05")])
                         ["hard_searches_12m"], 1)

    # Kills SVR mutant: previous updated on grouped searches too
    def test_previous_only_counted(self):
        searches = [search("2026-10-01"), search("2026-10-10"),
                    search("2026-10-20")]
        self.assertEqual(counts(searches)["hard_searches_12m"], 2)

    # Kills SVR mutant: sorted() removed
    def test_sorted_first(self):
        searches = [search("2026-10-20"), search("2026-10-01"),
                    search("2026-10-10")]
        self.assertEqual(counts(searches)["hard_searches_12m"], 2)

    # Kills ROR mutant: months <= 6 -> months < 6
    def test_six_months_in_both(self):
        self.assertEqual(counts([search("2026-05-01")])["hard_searches_6m"],
                         1)

    # Kills CRP mutant: 6 -> 7 in search window
    def test_seven_months_12m_only(self):
        self.assertEqual(counts([search("2026-04-01")]),
                         dict(ZERO, hard_searches_12m=1))

    # Kills SVR mutant: continue for opened None removed
    def test_none_opened_skipped(self):
        self.assertEqual(counts([], [acc(None)])["new_accounts_6m"], 0)

    # Kills ROR mutant: account months <= 6 -> < 6
    def test_account_six_months(self):
        self.assertEqual(counts([], [acc("2026-05-01")])["new_accounts_6m"],
                         1)

    # Kills CRP mutant: account 6 -> 7
    def test_account_seven_months(self):
        self.assertEqual(counts([], [acc("2026-04-01")])["new_accounts_6m"],
                         0)

    # Kills COR mutant: 0 <= months removed
    def test_future_account_ignored(self):
        self.assertEqual(counts([], [acc("2026-12-01")])["new_accounts_6m"],
                         0)

    # Kills AOR mutant: += 1 -> = 1
    def test_counts_accumulate(self):
        result = counts([search("2026-05-01"), search("2026-09-01")],
                        [acc("2026-06-01"), acc("2026-09-01")])
        self.assertEqual(result, {"hard_searches_6m": 2,
                                  "hard_searches_12m": 2,
                                  "new_accounts_6m": 2})


if __name__ == "__main__":
    unittest.main()
