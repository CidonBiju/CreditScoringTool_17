import unittest

from metrics.financial_metrics import calculate_overall_utilisation


def card(balance, limit):
    return {"id": "C", "type": "credit_card", "balance": balance,
            "limit": limit, "status": "open"}


class TestOverallUtilisationLoop(unittest.TestCase):
    """Simple loop tests for the accounts loop in
    calculate_overall_utilisation (US-M2-02)."""

    # Loop testing: skip the loop (0 iterations)
    def test_zero_iterations(self):
        self.assertIsNone(calculate_overall_utilisation([])["utilisation"])

    # Loop testing: 1 iteration
    def test_one_iteration(self):
        result = calculate_overall_utilisation([card(250, 1000)])
        self.assertEqual(result["utilisation"], 25.0)

    # Loop testing: 2 iterations
    def test_two_iterations(self):
        result = calculate_overall_utilisation([card(250, 1000),
                                                card(750, 1000)])
        self.assertEqual(result["utilisation"], 50.0)

    # Loop testing: m iterations (m = 5, typical number of accounts)
    def test_m_iterations(self):
        cards = [card(100, 1000) for _ in range(5)]
        self.assertEqual(calculate_overall_utilisation(cards)
                         ["utilisation"], 10.0)

    # Loop testing: n - 1, n and n + 1 iterations (n = 100)
    def test_n_minus_one_iterations(self):
        cards = [card(500, 1000) for _ in range(99)]
        self.assertEqual(calculate_overall_utilisation(cards)
                         ["utilisation"], 50.0)

    def test_n_iterations(self):
        cards = [card(500, 1000) for _ in range(100)]
        self.assertEqual(calculate_overall_utilisation(cards)
                         ["utilisation"], 50.0)

    def test_n_plus_one_iterations(self):
        cards = [card(500, 1000) for _ in range(101)]
        self.assertEqual(calculate_overall_utilisation(cards)
                         ["utilisation"], 50.0)

    # Loop testing: continue on the last iteration keeps earlier totals
    def test_continue_on_last_iteration(self):
        accounts = [card(300, 1000),
                    {"id": "L", "type": "loan", "balance": 9000,
                     "limit": 10000, "status": "open"}]
        self.assertEqual(calculate_overall_utilisation(accounts)
                         ["utilisation"], 30.0)


if __name__ == "__main__":
    unittest.main()
