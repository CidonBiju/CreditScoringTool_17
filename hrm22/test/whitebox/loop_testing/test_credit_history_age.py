import unittest

from metrics.financial_metrics import calculate_credit_history_age


TODAY = "2026-11-01"


def acc(opened, closed=None):
    return {"id": "A1", "opened": opened, "closed": closed}


class TestCreditHistoryAgeLoop(unittest.TestCase):
    """Simple loop tests for the accounts loop in
    calculate_credit_history_age (US-M2-04)."""

    # Loop testing: skip the loop (0 iterations)
    def test_zero_iterations(self):
        self.assertEqual(calculate_credit_history_age([], TODAY)
                         ["oldest_months"], 0)

    # Loop testing: 1 iteration
    def test_one_iteration(self):
        self.assertEqual(calculate_credit_history_age([acc("2024-11-01")],
                                                      TODAY)
                         ["average_months"], 24.0)

    # Loop testing: 2 iterations
    def test_two_iterations(self):
        accounts = [acc("2024-11-01"), acc("2022-11-01")]
        self.assertEqual(calculate_credit_history_age(accounts, TODAY)
                         ["average_months"], 36.0)

    # Loop testing: m iterations (m = 5, a typical credit file)
    def test_m_iterations(self):
        accounts = [acc("2021-11-01")] * 5
        result = calculate_credit_history_age(accounts, TODAY)
        self.assertEqual(result, {"oldest_months": 60,
                                  "average_months": 60.0,
                                  "thin_file": False})

    # Loop testing: n - 1, n and n + 1 iterations (n = 50)
    def test_n_minus_one_iterations(self):
        accounts = [acc("2025-11-01")] * 49
        self.assertEqual(calculate_credit_history_age(accounts, TODAY)
                         ["average_months"], 12.0)

    def test_n_iterations(self):
        accounts = [acc("2025-11-01")] * 50
        self.assertEqual(calculate_credit_history_age(accounts, TODAY)
                         ["average_months"], 12.0)

    def test_n_plus_one_iterations(self):
        accounts = [acc("2025-11-01")] * 51
        self.assertEqual(calculate_credit_history_age(accounts, TODAY)
                         ["average_months"], 12.0)

    # Loop testing: continue on the last iteration keeps earlier ages
    def test_continue_on_last_iteration(self):
        accounts = [acc("2024-11-01"), acc(None)]
        self.assertEqual(calculate_credit_history_age(accounts, TODAY)
                         ["oldest_months"], 24)


if __name__ == "__main__":
    unittest.main()
