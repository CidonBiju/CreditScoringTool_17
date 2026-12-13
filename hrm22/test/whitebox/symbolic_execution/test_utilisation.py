import unittest

from metrics.financial_metrics import calculate_overall_utilisation

# Symbolic input: a list of accounts, each with status S, type T,
# limit L and balance B. Totals: TB = sum of counted balances,
# TL = sum of counted limits, R = revolving accounts, V = invalid ones.
# The loop is unrolled for one account, then for two accounts where the
# path depends on both. Each row is one feasible path:
# (path id, path condition, concrete input, expected result).


def acc(acc_type, balance, limit, status="open"):
    return {"id": "A1", "type": acc_type, "balance": balance,
            "limit": limit, "status": status}


ERROR_PATHS = [
    ("P1", "len = 1 and S = open and T revolving and L <= 0 "
           "-> R = 1 and V = 1",
     [acc("credit_card", 10, 0)]),
    ("P2", "len = 2 and both open, revolving, L <= 0 -> R = V = 2",
     [acc("credit_card", 10, -1), acc("store_card", 5, 0)]),
]

VALUE_PATHS = [
    ("P3", "len = 0", [], {"utilisation": None, "over_limit_accounts": 0}),
    ("P4", "len = 1 and S = closed -> TL = 0",
     [acc("credit_card", 10, 100, "closed")],
     {"utilisation": None, "over_limit_accounts": 0}),
    ("P5", "len = 1 and S = open and T not revolving -> TL = 0",
     [acc("loan", 10, 100)],
     {"utilisation": None, "over_limit_accounts": 0}),
    ("P6", "T revolving and L > 0 and B < 0 and 100*TB/TL <= 100",
     [acc("credit_card", -10, 100)],
     {"utilisation": 0.0, "over_limit_accounts": 0}),
    ("P7", "T revolving and L > 0 and 0 <= B <= L and 100*TB/TL <= 100",
     [acc("credit_card", 40, 100)],
     {"utilisation": 40.0, "over_limit_accounts": 0}),
    ("P8", "T revolving and L > 0 and B > L and 100*TB/TL > 100",
     [acc("credit_card", 150, 100)],
     {"utilisation": 100.0, "over_limit_accounts": 1}),
    ("P9", "len = 2 and first L <= 0, second L > 0 -> V < R",
     [acc("credit_card", 10, 0), acc("credit_card", 20, 100)],
     {"utilisation": 20.0, "over_limit_accounts": 0}),
    ("P10", "len = 2 and first B > L, second B <= L and 100*TB/TL <= 100",
     [acc("credit_card", 150, 100), acc("credit_card", 0, 200)],
     {"utilisation": 50.0, "over_limit_accounts": 1}),
]


class TestOverallUtilisationSymbolic(unittest.TestCase):
    """Symbolic execution tests for calculate_overall_utilisation
    (US-M2-02)."""

    # Symbolic execution: every error path raises ValueError
    def test_error_paths(self):
        for path_id, condition, accounts in ERROR_PATHS:
            with self.subTest(path=path_id, condition=condition):
                with self.assertRaises(ValueError):
                    calculate_overall_utilisation(accounts)

    # Symbolic execution: every value path returns the expected result
    def test_value_paths(self):
        for path_id, condition, accounts, expected in VALUE_PATHS:
            with self.subTest(path=path_id, condition=condition):
                self.assertEqual(calculate_overall_utilisation(accounts),
                                 expected)


if __name__ == "__main__":
    unittest.main()
