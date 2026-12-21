import unittest

from metrics.financial_metrics import calculate_credit_history_age

# Symbolic input: a list of accounts, each with open date O and close
# date C (or None), and today T. M(a, b) = whole months from a to b.
# The loop is unrolled for one account, then for three accounts where
# the thin-file decision changes. Each row is one feasible path:
# (path id, path condition, concrete input, expected result).
TODAY = "2026-11-01"
EMPTY = {"oldest_months": 0, "average_months": 0.0, "thin_file": True}


def acc(opened, closed=None):
    return {"id": "A1", "opened": opened, "closed": closed}


ERROR_PATHS = [
    ("P1", "len = 1 and O != None and O > T", [acc("2027-01-01")]),
    ("P2", "len = 1 and O <= T and C != None and C < O",
     [acc("2020-11-01", "2019-11-01")]),
]

VALUE_PATHS = [
    ("P3", "len = 0", [], EMPTY),
    ("P4", "len = 1 and O = None -> no ages", [acc(None)], EMPTY),
    ("P5", "len = 1 and O <= T and C != None and C >= O and M(C, T) > 72",
     [acc("2015-01-01", "2019-01-01")], EMPTY),
    ("P6", "len = 1 and O <= T and C != None and C >= O and M(C, T) <= 72",
     [acc("2020-11-01", "2025-11-01")],
     {"oldest_months": 72, "average_months": 72.0, "thin_file": True}),
    ("P7", "len = 1 and O <= T and C = None and M(O, T) < 6",
     [acc("2026-08-01")],
     {"oldest_months": 3, "average_months": 3.0, "thin_file": True}),
    ("P8", "len = 3 and all O <= T, C = None and max M(O, T) >= 6",
     [acc("2020-11-01"), acc("2022-11-01"), acc("2024-11-01")],
     {"oldest_months": 72, "average_months": 48.0, "thin_file": False}),
    ("P9", "len = 3 and all O <= T, C = None and max M(O, T) < 6",
     [acc("2026-08-01"), acc("2026-09-01"), acc("2026-10-01")],
     {"oldest_months": 3, "average_months": 2.0, "thin_file": True}),
]


class TestCreditHistoryAgeSymbolic(unittest.TestCase):
    """Symbolic execution tests for calculate_credit_history_age
    (US-M2-04)."""

    # Symbolic execution: every error path raises ValueError
    def test_error_paths(self):
        for path_id, condition, accounts in ERROR_PATHS:
            with self.subTest(path=path_id, condition=condition):
                with self.assertRaises(ValueError):
                    calculate_credit_history_age(accounts, TODAY)

    # Symbolic execution: every value path returns the expected result
    def test_value_paths(self):
        for path_id, condition, accounts, expected in VALUE_PATHS:
            with self.subTest(path=path_id, condition=condition):
                self.assertEqual(calculate_credit_history_age(accounts,
                                                              TODAY),
                                 expected)


if __name__ == "__main__":
    unittest.main()
