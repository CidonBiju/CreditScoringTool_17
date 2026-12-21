import unittest

from metrics.financial_metrics import analyse_card_utilisation


def card(card_id, balance, limit, status="open"):
    return {"id": card_id, "balance": balance, "limit": limit,
            "status": status}

EMPTY = {"highest_pct": None, "highest_card_id": None, "cards_over_30": 0,
         "cards_over_75": 0, "over_limit": 0, "single_card_maxed": False}


class TestCardUtilisationMutation(unittest.TestCase):
    """Tests written to kill mutants of analyse_card_utilisation
    (US-M2-05)."""

    # Kills COR mutant: not cards -> cards
    def test_empty(self):
        self.assertEqual(analyse_card_utilisation([]), EMPTY)

    # Kills ROR mutant: == "closed" -> != "closed"
    def test_closed_skipped(self):
        cards = [card("A", 90, 100, "closed"), card("B", 10, 100)]
        self.assertEqual(analyse_card_utilisation(cards)["highest_pct"], 10.0)

    # Kills ROR mutant: limit <= 0 -> limit < 0
    def test_zero_limit_skipped(self):
        self.assertEqual(analyse_card_utilisation([card("A", 0, 0)]), EMPTY)

    # Kills ROR mutant: limit <= 0 -> limit <= 1
    def test_limit_one(self):
        self.assertEqual(analyse_card_utilisation([card("A", 0.5, 1)])
                         ["highest_pct"], 50.0)

    # Kills SVR mutant: balance = 0 -> balance = limit
    def test_negative_balance(self):
        self.assertEqual(analyse_card_utilisation([card("A", -5, 100)])
                         ["highest_pct"], 0.0)

    # Kills AOR mutant: balance / limit -> limit / balance
    def test_division(self):
        self.assertEqual(analyse_card_utilisation([card("A", 25, 100)])
                         ["highest_pct"], 25.0)

    # Kills SVR mutant: round(..., 2) -> round(..., 1)
    def test_two_decimals(self):
        self.assertEqual(analyse_card_utilisation([card("A", 1, 3)])
                         ["highest_pct"], 33.33)

    # Kills ROR mutant: pct > 100 -> pct >= 100
    def test_exactly_100(self):
        self.assertEqual(analyse_card_utilisation([card("A", 100, 100)])
                         ["over_limit"], 0)

    # Kills ROR mutant: pct > 75 -> pct >= 75
    def test_exactly_75(self):
        self.assertEqual(analyse_card_utilisation([card("A", 75, 100)])
                         ["cards_over_75"], 0)

    # Kills ROR mutant: pct > 30 -> pct >= 30
    def test_exactly_30(self):
        self.assertEqual(analyse_card_utilisation([card("A", 30, 100)])
                         ["cards_over_30"], 0)

    # Kills UOI mutants: += 1 -> -= 1 on each band
    def test_all_bands_counted(self):
        result = analyse_card_utilisation([card("A", 150, 100)])
        self.assertEqual((result["over_limit"], result["cards_over_75"],
                          result["cards_over_30"]), (1, 1, 1))

    # Kills ROR mutant: pct > highest -> pct < highest
    def test_highest_replaced(self):
        cards = [card("A", 10, 100), card("B", 60, 100)]
        self.assertEqual(analyse_card_utilisation(cards)["highest_card_id"],
                         "B")

    # Kills ROR mutant: pct > highest -> pct >= highest
    def test_tie_keeps_first(self):
        cards = [card("A", 60, 100), card("B", 60, 100)]
        self.assertEqual(analyse_card_utilisation(cards)["highest_card_id"],
                         "A")

    # Kills ROR mutant: valid == 1 -> valid >= 1
    def test_two_cards_not_single(self):
        cards = [card("A", 95, 100), card("B", 95, 100)]
        self.assertFalse(analyse_card_utilisation(cards)
                         ["single_card_maxed"])

    # Kills ROR mutant: highest > 90 -> highest >= 90
    def test_single_at_90(self):
        self.assertFalse(analyse_card_utilisation([card("A", 90, 100)])
                         ["single_card_maxed"])

    # Kills COR mutant: and -> or
    def test_single_low_card(self):
        self.assertFalse(analyse_card_utilisation([card("A", 10, 100)])
                         ["single_card_maxed"])

    # Kills SVR mutant: single_card_maxed = True -> False
    def test_single_maxed(self):
        self.assertTrue(analyse_card_utilisation([card("A", 91, 100)])
                        ["single_card_maxed"])


if __name__ == "__main__":
    unittest.main()
