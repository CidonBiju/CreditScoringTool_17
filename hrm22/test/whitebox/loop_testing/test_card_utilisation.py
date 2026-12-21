import unittest

from metrics.financial_metrics import analyse_card_utilisation


def card(card_id, balance, limit, status="open"):
    return {"id": card_id, "balance": balance, "limit": limit,
            "status": status}



class TestCardUtilisationLoop(unittest.TestCase):
    """Simple loop tests for the cards loop in analyse_card_utilisation
    (US-M2-05)."""

    # Loop testing: skip the loop (0 iterations)
    def test_zero_iterations(self):
        self.assertIsNone(analyse_card_utilisation([])["highest_pct"])

    # Loop testing: 1 iteration
    def test_one_iteration(self):
        self.assertEqual(analyse_card_utilisation([card("A", 40, 100)])
                         ["cards_over_30"], 1)

    # Loop testing: 2 iterations
    def test_two_iterations(self):
        cards = [card("A", 40, 100), card("B", 80, 100)]
        self.assertEqual(analyse_card_utilisation(cards)["cards_over_30"], 2)

    # Loop testing: m iterations (m = 5, a typical wallet)
    def test_m_iterations(self):
        cards = [card(str(i), 40, 100) for i in range(5)]
        self.assertEqual(analyse_card_utilisation(cards)["cards_over_30"], 5)

    # Loop testing: n - 1, n and n + 1 iterations (n = 20)
    def test_n_minus_one_iterations(self):
        cards = [card(str(i), 40, 100) for i in range(19)]
        self.assertEqual(analyse_card_utilisation(cards)["cards_over_30"],
                         19)

    def test_n_iterations(self):
        cards = [card(str(i), 40, 100) for i in range(20)]
        self.assertEqual(analyse_card_utilisation(cards)["cards_over_30"],
                         20)

    def test_n_plus_one_iterations(self):
        cards = [card(str(i), 40, 100) for i in range(21)]
        self.assertEqual(analyse_card_utilisation(cards)["cards_over_30"],
                         21)

    # Loop testing: continue on the last iteration keeps earlier results
    def test_continue_on_last_iteration(self):
        cards = [card("A", 95, 100), card("B", 10, 100, "closed")]
        self.assertTrue(analyse_card_utilisation(cards)["single_card_maxed"])


if __name__ == "__main__":
    unittest.main()
