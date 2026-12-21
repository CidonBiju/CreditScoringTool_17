import unittest

from metrics.financial_metrics import analyse_card_utilisation


def card(card_id, balance, limit, status="open"):
    return {"id": card_id, "balance": balance, "limit": limit,
            "status": status}



class TestCardUtilisationConditions(unittest.TestCase):
    """Condition tests for analyse_card_utilisation (US-M2-05)."""

    # Condition not cards: True
    def test_no_cards_true(self):
        self.assertIsNone(analyse_card_utilisation([])["highest_pct"])

    # Condition not cards: False
    def test_no_cards_false(self):
        self.assertEqual(analyse_card_utilisation([card("A", 10, 100)])
                         ["highest_pct"], 10.0)

    # Condition status == closed: True
    def test_closed_true(self):
        self.assertIsNone(analyse_card_utilisation(
            [card("A", 10, 100, "closed")])["highest_pct"])

    # Condition status == closed: False
    def test_closed_false(self):
        self.assertEqual(analyse_card_utilisation([card("A", 20, 100)])
                         ["highest_pct"], 20.0)

    # Condition limit <= 0: True
    def test_limit_true(self):
        self.assertIsNone(analyse_card_utilisation([card("A", 10, -5)])
                          ["highest_pct"])

    # Condition limit <= 0: False
    def test_limit_false(self):
        self.assertEqual(analyse_card_utilisation([card("A", 0, 1)])
                         ["highest_pct"], 0.0)

    # Condition balance < 0: True
    def test_negative_true(self):
        self.assertEqual(analyse_card_utilisation([card("A", -1, 100)])
                         ["highest_pct"], 0.0)

    # Condition balance < 0: False
    def test_negative_false(self):
        self.assertEqual(analyse_card_utilisation([card("A", 1, 100)])
                         ["highest_pct"], 1.0)

    # Condition pct > 100: True
    def test_over_100_true(self):
        self.assertEqual(analyse_card_utilisation([card("A", 120, 100)])
                         ["over_limit"], 1)

    # Condition pct > 100: False
    def test_over_100_false(self):
        self.assertEqual(analyse_card_utilisation([card("A", 100, 100)])
                         ["over_limit"], 0)

    # Condition pct > 75: True
    def test_over_75_true(self):
        self.assertEqual(analyse_card_utilisation([card("A", 80, 100)])
                         ["cards_over_75"], 1)

    # Condition pct > 75: False
    def test_over_75_false(self):
        self.assertEqual(analyse_card_utilisation([card("A", 75, 100)])
                         ["cards_over_75"], 0)

    # Condition pct > 30: True
    def test_over_30_true(self):
        self.assertEqual(analyse_card_utilisation([card("A", 31, 100)])
                         ["cards_over_30"], 1)

    # Condition pct > 30: False
    def test_over_30_false(self):
        self.assertEqual(analyse_card_utilisation([card("A", 30, 100)])
                         ["cards_over_30"], 0)

    # Compound highest is None or pct > highest: (T, -) first card
    def test_highest_first_card(self):
        self.assertEqual(analyse_card_utilisation([card("A", 10, 100)])
                         ["highest_card_id"], "A")

    # Compound highest is None or pct > highest: (F, T) new highest
    def test_highest_ft(self):
        self.assertEqual(analyse_card_utilisation(
            [card("A", 10, 100), card("B", 50, 100)])["highest_card_id"], "B")

    # Compound highest is None or pct > highest: (F, F) not higher
    def test_highest_ff(self):
        self.assertEqual(analyse_card_utilisation(
            [card("A", 50, 100), card("B", 50, 100)])["highest_card_id"], "A")

    # Compound valid == 1 and highest > 90: (T, T)
    def test_maxed_tt(self):
        self.assertTrue(analyse_card_utilisation([card("A", 95, 100)])
                        ["single_card_maxed"])

    # Compound valid == 1 and highest > 90: (T, F)
    def test_maxed_tf(self):
        self.assertFalse(analyse_card_utilisation([card("A", 90, 100)])
                         ["single_card_maxed"])

    # Compound valid == 1 and highest > 90: (F, T)
    def test_maxed_ft(self):
        self.assertFalse(analyse_card_utilisation(
            [card("A", 95, 100), card("B", 10, 100)])["single_card_maxed"])


if __name__ == "__main__":
    unittest.main()
