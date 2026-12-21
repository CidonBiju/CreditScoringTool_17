import unittest

from metrics.financial_metrics import analyse_card_utilisation


def card(card_id, balance, limit, status="open"):
    return {"id": card_id, "balance": balance, "limit": limit,
            "status": status}

EMPTY = {"highest_pct": None, "highest_card_id": None, "cards_over_30": 0,
         "cards_over_75": 0, "over_limit": 0, "single_card_maxed": False}


class TestCardUtilisationStatementBranch(unittest.TestCase):
    """Minimal test set giving 100% statement and branch coverage of
    analyse_card_utilisation (US-M2-05)."""

    # Branch: empty list returns early
    def test_empty(self):
        self.assertEqual(analyse_card_utilisation([]), EMPTY)

    # Branches: closed, invalid limit, negative balance, every band and
    # both outcomes of the highest check in one run
    def test_every_loop_branch(self):
        cards = [card("A", 50, 100, "closed"), card("B", 50, 0),
                 card("C", -10, 100), card("D", 120, 100),
                 card("E", 50, 100)]
        self.assertEqual(analyse_card_utilisation(cards),
                         {"highest_pct": 120.0, "highest_card_id": "D",
                          "cards_over_30": 2, "cards_over_75": 1,
                          "over_limit": 1, "single_card_maxed": False})

    # Branch: single maxed card
    def test_single_maxed(self):
        self.assertTrue(analyse_card_utilisation([card("A", 95, 100)])
                        ["single_card_maxed"])


if __name__ == "__main__":
    unittest.main()
