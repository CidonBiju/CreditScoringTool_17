import unittest

from metrics.financial_metrics import analyse_card_utilisation

# Symbolic input: a list of cards, each with status S, limit L and
# balance B. P = round(max(B, 0) / L * 100, 2), H = highest P so far,
# V = number of valid cards. The function has no error paths. The loop
# is unrolled for one card, then for two cards where H and V matter.
# Each row: (path id, path condition, concrete input, expected result).
EMPTY = {"highest_pct": None, "highest_card_id": None, "cards_over_30": 0,
         "cards_over_75": 0, "over_limit": 0, "single_card_maxed": False}




def card(card_id, balance, limit, status="open"):
    return {"id": card_id, "balance": balance, "limit": limit,
            "status": status}


PATHS = [
    ("P1", "len = 0", [], EMPTY),
    ("P2", "len = 1 and S = closed -> V = 0",
     [card("A", 50, 100, "closed")], EMPTY),
    ("P3", "len = 1 and S = open and L <= 0 -> V = 0",
     [card("A", 50, 0)], EMPTY),
    ("P4", "len = 1 and L > 0 and B < 0 -> P = 0, V = 1, H <= 90",
     [card("A", -5, 100)], dict(EMPTY, highest_pct=0.0,
                                highest_card_id="A")),
    ("P5", "len = 1 and 30 < P <= 75 and P <= 90",
     [card("A", 50, 100)], dict(EMPTY, highest_pct=50.0,
                                highest_card_id="A", cards_over_30=1)),
    ("P6", "len = 1 and 90 < P <= 100 -> single maxed",
     [card("A", 95, 100)], dict(EMPTY, highest_pct=95.0,
                                highest_card_id="A", cards_over_30=1,
                                cards_over_75=1, single_card_maxed=True)),
    ("P7", "len = 1 and P > 100 -> all bands, single maxed",
     [card("A", 120, 100)], dict(EMPTY, highest_pct=120.0,
                                 highest_card_id="A", cards_over_30=1,
                                 cards_over_75=1, over_limit=1,
                                 single_card_maxed=True)),
    ("P8", "len = 2, both valid, P2 > P1 -> H from second card, V = 2",
     [card("A", 20, 100), card("B", 95, 100)],
     dict(EMPTY, highest_pct=95.0, highest_card_id="B", cards_over_30=1,
          cards_over_75=1)),
    ("P9", "len = 2, both valid, P2 <= P1 -> H from first card",
     [card("A", 95, 100), card("B", 20, 100)],
     dict(EMPTY, highest_pct=95.0, highest_card_id="A", cards_over_30=1,
          cards_over_75=1)),
]


class TestCardUtilisationSymbolic(unittest.TestCase):
    """Symbolic execution tests for analyse_card_utilisation (US-M2-05)."""

    # Symbolic execution: every feasible path returns the expected result
    def test_paths(self):
        for path_id, condition, cards, expected in PATHS:
            with self.subTest(path=path_id, condition=condition):
                self.assertEqual(analyse_card_utilisation(cards), expected)


if __name__ == "__main__":
    unittest.main()
