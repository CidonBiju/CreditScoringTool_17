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


class TestRecentActivityLoop(unittest.TestCase):
    """Simple loop tests for the searches loop and the accounts loop in
    calculate_recent_credit_activity (US-M2-08)."""

    # Loop testing: skip both loops (0 iterations)
    def test_zero_iterations(self):
        self.assertEqual(counts([], []), ZERO)

    # Loop testing: 1 iteration of each loop
    def test_one_iteration(self):
        self.assertEqual(counts([search("2026-10-01")], [acc("2026-10-01")]),
                         {"hard_searches_6m": 1, "hard_searches_12m": 1,
                          "new_accounts_6m": 1})

    # Loop testing: 2 iterations of each loop
    def test_two_iterations(self):
        result = counts([search("2026-06-01"), search("2026-09-01")],
                        [acc("2026-06-01"), acc("2026-09-01")])
        self.assertEqual(result["hard_searches_6m"], 2)
        self.assertEqual(result["new_accounts_6m"], 2)

    # Loop testing: typical number (m = 5), each a month apart
    def test_typical_iterations(self):
        searches = [search("2026-%02d-01" % m) for m in range(6, 11)]
        self.assertEqual(counts(searches)["hard_searches_6m"], 5)

    # Loop testing: n - 1, n and n + 1 iterations (n = 20), all grouped
    def test_large_iterations_grouped(self):
        for n in (19, 20, 21):
            with self.subTest(n=n):
                self.assertEqual(counts([search("2026-10-01")] * n)
                                 ["hard_searches_6m"], 1)

    # Loop testing: n - 1, n and n + 1 account iterations (n = 20)
    def test_large_account_iterations(self):
        for n in (19, 20, 21):
            with self.subTest(n=n):
                self.assertEqual(counts([], [acc("2026-10-01")] * n)
                                 ["new_accounts_6m"], n)

    # Loop testing: grouping chains from the last counted search
    def test_chain_uses_counted_search(self):
        searches = [search("2026-10-01"), search("2026-10-10"),
                    search("2026-10-20")]
        self.assertEqual(counts(searches)["hard_searches_6m"], 2)

    # Loop testing: raise stops the loop on the last search
    def test_raise_on_last_iteration(self):
        with self.assertRaises(ValueError):
            counts([search("2026-10-01"), search("2026-10-02", "other")])


if __name__ == "__main__":
    unittest.main()
