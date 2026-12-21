import unittest

from metrics.financial_metrics import calculate_credit_history_age

# Concolic testing: start from one concrete input, record its path
# condition, negate one condition, solve for a new input, and repeat
# until every branch has been explored.
# Each row: (iteration, condition negated, new concrete input, expected).
TODAY = "2026-11-01"
EMPTY = {"oldest_months": 0, "average_months": 0.0, "thin_file": True}


def acc(opened, closed=None):
    return {"id": "A1", "opened": opened, "closed": closed}


VALUE_ITERATIONS = [
    (1, "none (initial concrete input)",
     [acc("2020-11-01"), acc("2024-11-01")],
     {"oldest_months": 72, "average_months": 48.0, "thin_file": True}),
    (2, "len(ages) < 3 -> len(ages) >= 3",
     [acc("2020-11-01"), acc("2024-11-01"), acc("2025-11-01")],
     {"oldest_months": 72, "average_months": 36.0, "thin_file": False}),
    (3, "oldest >= 6 -> oldest < 6",
     [acc("2026-08-01"), acc("2026-09-01"), acc("2026-10-01")],
     {"oldest_months": 3, "average_months": 2.0, "thin_file": True}),
    (4, "C = None -> C != None and M(C, T) <= 72",
     [acc("2020-11-01", "2025-11-01")],
     {"oldest_months": 72, "average_months": 72.0, "thin_file": True}),
    (5, "M(C, T) <= 72 -> M(C, T) > 72",
     [acc("2015-01-01", "2019-01-01")], EMPTY),
    (6, "O != None -> O = None", [acc(None)], EMPTY),
    (7, "len > 0 -> len = 0", [], EMPTY),
]

ERROR_ITERATIONS = [
    (8, "O <= T -> O > T", [acc("2027-01-01")]),
    (9, "C >= O -> C < O", [acc("2020-11-01", "2019-11-01")]),
]


class TestCreditHistoryAgeConcolic(unittest.TestCase):
    """Concolic tests for calculate_credit_history_age (US-M2-04)."""

    # Concolic testing: each new input returns the expected result
    def test_value_iterations(self):
        for step, negated, accounts, expected in VALUE_ITERATIONS:
            with self.subTest(iteration=step, negated=negated):
                self.assertEqual(calculate_credit_history_age(accounts,
                                                              TODAY),
                                 expected)

    # Concolic testing: inputs that reach the error branch raise
    def test_error_iterations(self):
        for step, negated, accounts in ERROR_ITERATIONS:
            with self.subTest(iteration=step, negated=negated):
                with self.assertRaises(ValueError):
                    calculate_credit_history_age(accounts, TODAY)


if __name__ == "__main__":
    unittest.main()
