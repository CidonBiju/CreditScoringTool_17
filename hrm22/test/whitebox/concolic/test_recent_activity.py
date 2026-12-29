import unittest

from metrics.financial_metrics import calculate_recent_credit_activity

# Concolic testing: start from one concrete input, record its path
# condition, negate one condition, solve for a new input, and repeat
# until every branch has been explored.
# Each row: (iteration, condition negated, searches, accounts, expected).

TODAY = "2026-11-01"
ZERO = {"hard_searches_6m": 0, "hard_searches_12m": 0, "new_accounts_6m": 0}


def search(when, kind="hard"):
    return {"date": when, "kind": kind}


def acc(opened):
    return {"id": "A1", "opened": opened}


def counts(searches, accounts=()):
    return calculate_recent_credit_activity(list(searches), list(accounts),
                                            TODAY)


VALUE_ITERATIONS = [
    (1, "none (initial concrete input)", [search("2026-10-01")], [],
     dict(ZERO, hard_searches_6m=1, hard_searches_12m=1)),
    (2, "M(D) <= 6 -> M(D) > 6", [search("2026-03-01")], [],
     dict(ZERO, hard_searches_12m=1)),
    (3, "M(D) <= 12 -> M(D) > 12", [search("2025-09-01")], [], ZERO),
    (4, "K = hard -> K = soft", [search("2026-10-01", "soft")], [], ZERO),
    (5, "P = None -> P set and D - P <= 14",
     [search("2026-10-01"), search("2026-10-14")], [],
     dict(ZERO, hard_searches_6m=1, hard_searches_12m=1)),
    (6, "D - P <= 14 -> D - P > 14",
     [search("2026-10-01"), search("2026-10-16")], [],
     dict(ZERO, hard_searches_6m=2, hard_searches_12m=2)),
    (7, "len(A) = 0 -> len(A) = 1 and 0 <= M(O) <= 6",
     [], [acc("2026-07-15")], dict(ZERO, new_accounts_6m=1)),
    (8, "M(O) <= 6 -> M(O) > 6", [], [acc("2026-01-15")], ZERO),
    (9, "O != None -> O = None", [], [acc(None)], ZERO),
    (10, "0 <= M(O) -> M(O) < 0", [], [acc("2027-02-01")], ZERO),
]

ERROR_ITERATIONS = [
    (11, "D <= T -> D > T", [search("2026-11-15")]),
    (12, "K = hard -> K unknown", [search("2026-10-01", "medium")]),
]


class TestRecentActivityConcolic(unittest.TestCase):
    """Concolic tests for calculate_recent_credit_activity (US-M2-08)."""

    # Concolic testing: each new input returns the expected result
    def test_value_iterations(self):
        for step, negated, searches, accounts, expected in VALUE_ITERATIONS:
            with self.subTest(iteration=step, negated=negated):
                self.assertEqual(counts(searches, accounts), expected)

    # Concolic testing: each error input raises ValueError
    def test_error_iterations(self):
        for step, negated, searches in ERROR_ITERATIONS:
            with self.subTest(iteration=step, negated=negated):
                with self.assertRaises(ValueError):
                    counts(searches)


if __name__ == "__main__":
    unittest.main()
