import unittest

from metrics.financial_metrics import analyse_card_utilisation


def card(card_id, balance, limit, status="open"):
    return {"id": card_id, "balance": balance, "limit": limit,
            "status": status}

EMPTY = {"highest_pct": None, "highest_card_id": None, "cards_over_30": 0,
         "cards_over_75": 0, "over_limit": 0, "single_card_maxed": False}


class TestCardUtilisationCategoryPartition(unittest.TestCase):
    """Category partition tests for analyse_card_utilisation (US-M2-05).

    Test frames come from card_utilisation.tsl in this folder.
    """

    # Equivalence partition: empty list (acceptance criterion 3)
    def test_empty_list(self):
        self.assertEqual(analyse_card_utilisation([]), EMPTY)

    # Equivalence partition: three cards (acceptance criterion 1)
    def test_three_cards(self):
        result = analyse_card_utilisation([card("A", 900, 1000),
                                           card("B", 100, 2000),
                                           card("C", 3100, 3000)])
        self.assertEqual(result, {"highest_pct": 103.33,
                                  "highest_card_id": "C",
                                  "cards_over_30": 2, "cards_over_75": 2,
                                  "over_limit": 1,
                                  "single_card_maxed": False})

    # Equivalence partition: single maxed card (acceptance criterion 2)
    def test_single_maxed_card(self):
        result = analyse_card_utilisation([card("D", 950, 1000)])
        self.assertEqual(result["highest_pct"], 95.0)
        self.assertTrue(result["single_card_maxed"])

    # Equivalence partition: closed card skipped
    def test_closed_card_skipped(self):
        self.assertEqual(analyse_card_utilisation(
            [card("A", 900, 1000, "closed")]), EMPTY)

    # Equivalence partition: invalid limit skipped
    def test_invalid_limit_skipped(self):
        self.assertEqual(analyse_card_utilisation([card("A", 50, 0)]),
                         EMPTY)

    # Equivalence partition: negative balance treated as 0
    def test_negative_balance(self):
        result = analyse_card_utilisation([card("A", -40, 1000)])
        self.assertEqual(result["highest_pct"], 0.0)

    # Equivalence partition: low use card in no band
    def test_low_use(self):
        result = analyse_card_utilisation([card("A", 200, 1000)])
        self.assertEqual((result["cards_over_30"], result["cards_over_75"]),
                         (0, 0))

    # Equivalence partition: moderate use counts over 30 only
    def test_moderate_use(self):
        result = analyse_card_utilisation([card("A", 500, 1000)])
        self.assertEqual((result["cards_over_30"], result["cards_over_75"]),
                         (1, 0))

    # Boundary value: exactly 30% is not over 30
    def test_exactly_30(self):
        self.assertEqual(analyse_card_utilisation([card("A", 300, 1000)])
                         ["cards_over_30"], 0)

    # Boundary value: just above 30%
    def test_just_above_30(self):
        self.assertEqual(analyse_card_utilisation([card("A", 301, 1000)])
                         ["cards_over_30"], 1)

    # Boundary value: exactly 75% is not over 75
    def test_exactly_75(self):
        self.assertEqual(analyse_card_utilisation([card("A", 750, 1000)])
                         ["cards_over_75"], 0)

    # Boundary value: exactly 100% is not over limit
    def test_exactly_100(self):
        self.assertEqual(analyse_card_utilisation([card("A", 1000, 1000)])
                         ["over_limit"], 0)

    # Boundary value: just above 100% keeps the real value
    def test_just_above_100(self):
        result = analyse_card_utilisation([card("A", 1001, 1000)])
        self.assertEqual((result["highest_pct"], result["over_limit"]),
                         (100.1, 1))

    # Boundary value: single card at exactly 90% is not maxed
    def test_single_card_90(self):
        self.assertFalse(analyse_card_utilisation([card("A", 900, 1000)])
                         ["single_card_maxed"])

    # Equivalence partition: two cards above 90% are not "single" maxed
    def test_two_high_cards(self):
        result = analyse_card_utilisation([card("A", 950, 1000),
                                           card("B", 990, 1000)])
        self.assertFalse(result["single_card_maxed"])
        self.assertEqual(result["highest_card_id"], "B")


if __name__ == "__main__":
    unittest.main()
