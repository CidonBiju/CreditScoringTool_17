import unittest

from metrics.financial_metrics import calculate_recent_credit_activity

# Symbolic input: searches S sorted by date, each with date D and kind K,
# accounts A with open date O, and today T. M(D) is the age in months,
# P is the previous counted hard search. Each loop is unrolled for up to
# two items. Each row is one feasible path:
# (path id, path condition, searches, accounts, expected result).

TODAY = "2026-11-01"
ZERO = {"hard_searches_6m": 0, "hard_searches_12m": 0, "new_accounts_6m": 0}


def search(when, kind="hard"):
    return {"date": when, "kind": kind}


def acc(opened):
    return {"id": "A1", "opened": opened}


def counts(searches, accounts=()):
    return calculate_recent_credit_activity(list(searches), list(accounts),
                                            TODAY)


ERROR_PATHS = [
    ("P1", "len(S) = 1 and D > T", [search("2027-01-01")]),
    ("P2", "len(S) = 1 and D <= T and K not in {hard, soft}",
     [search("2026-10-01", "medium")]),
]

VALUE_PATHS = [
    ("P3", "len(S) = 0 and len(A) = 0", [], [], ZERO),
    ("P4", "K = soft", [search("2026-10-01", "soft")], [], ZERO),
    ("P5", "K = hard and M(D) > 12", [search("2025-10-01")], [], ZERO),
    ("P6", "K = hard and M(D) <= 6 and P = None",
     [search("2026-10-01")], [], dict(ZERO, hard_searches_6m=1,
                                      hard_searches_12m=1)),
    ("P7", "K = hard and 6 < M(D) <= 12 and P = None",
     [search("2026-03-01")], [], dict(ZERO, hard_searches_12m=1)),
    ("P8", "two hard and D1 - P <= 14",
     [search("2026-10-01"), search("2026-10-10")], [],
     dict(ZERO, hard_searches_6m=1, hard_searches_12m=1)),
    ("P9", "two hard and D1 - P > 14",
     [search("2026-10-01"), search("2026-10-20")], [],
     dict(ZERO, hard_searches_6m=2, hard_searches_12m=2)),
    ("P10", "len(A) = 1 and O = None", [], [acc(None)], ZERO),
    ("P11", "len(A) = 1 and 0 <= M(O) <= 6", [], [acc("2026-07-15")],
     dict(ZERO, new_accounts_6m=1)),
    ("P12", "len(A) = 1 and M(O) > 6", [], [acc("2025-07-15")], ZERO),
    ("P13", "len(A) = 1 and M(O) < 0", [], [acc("2026-12-15")], ZERO),
]


class TestRecentActivitySymbolic(unittest.TestCase):
    """Symbolic execution tests for calculate_recent_credit_activity
    (US-M2-08)."""

    # Symbolic execution: every error path raises ValueError
    def test_error_paths(self):
        for path_id, condition, searches in ERROR_PATHS:
            with self.subTest(path=path_id, condition=condition):
                with self.assertRaises(ValueError):
                    counts(searches)

    # Symbolic execution: every value path returns the expected result
    def test_value_paths(self):
        for path_id, condition, searches, accounts, expected in VALUE_PATHS:
            with self.subTest(path=path_id, condition=condition):
                self.assertEqual(counts(searches, accounts), expected)


if __name__ == "__main__":
    unittest.main()
