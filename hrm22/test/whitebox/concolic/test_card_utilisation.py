import unittest

from metrics.financial_metrics import analyse_card_utilisation

# Concolic testing: start from one concrete input, record its path
# condition, negate one condition, solve for a new input, and repeat
# until every branch has been explored. The function has no error paths.
# Each row: (iteration, condition negated, new concrete input, expected).
EMPTY = {"highest_pct": None, "highest_card_id": None, "cards_over_30": 0,
         "cards_over_75": 0, "over_limit": 0, "single_card_maxed": False}




def card(card_id, balance, limit, status="open"):
    return {"id": card_id, "balance": balance, "limit": limit,
            "status": status}


ITERATIONS = [
    (1, "none (initial concrete input)", [card("A", 50, 100)],
     dict(EMPTY, highest_pct=50.0, highest_card_id="A", cards_over_30=1)),
    (2, "P <= 75 -> P > 75 (and > 90)", [card("A", 95, 100)],
     dict(EMPTY, highest_pct=95.0, highest_card_id="A", cards_over_30=1,
          cards_over_75=1, single_card_maxed=True)),
    (3, "P <= 100 -> P > 100", [card("A", 110, 100)],
     dict(EMPTY, highest_pct=110.0, highest_card_id="A", cards_over_30=1,
          cards_over_75=1, over_limit=1, single_card_maxed=True)),
    (4, "P > 30 -> P <= 30", [card("A", 20, 100)],
     dict(EMPTY, highest_pct=20.0, highest_card_id="A")),
    (5, "B >= 0 -> B < 0", [card("A", -20, 100)],
     dict(EMPTY, highest_pct=0.0, highest_card_id="A")),
    (6, "V = 1 -> V = 2 (add a lower card)",
     [card("A", 95, 100), card("B", 20, 100)],
     dict(EMPTY, highest_pct=95.0, highest_card_id="A", cards_over_30=1,
          cards_over_75=1)),
    (7, "P2 <= H -> P2 > H", [card("A", 20, 100), card("B", 95, 100)],
     dict(EMPTY, highest_pct=95.0, highest_card_id="B", cards_over_30=1,
          cards_over_75=1)),
    (8, "L > 0 -> L <= 0", [card("A", 20, 0)], EMPTY),
    (9, "S = open -> S = closed", [card("A", 20, 100, "closed")], EMPTY),
    (10, "len > 0 -> len = 0", [], EMPTY),
]


class TestCardUtilisationConcolic(unittest.TestCase):
    """Concolic tests for analyse_card_utilisation (US-M2-05)."""

    # Concolic testing: each new input returns the expected result
    def test_iterations(self):
        for step, negated, cards, expected in ITERATIONS:
            with self.subTest(iteration=step, negated=negated):
                self.assertEqual(analyse_card_utilisation(cards), expected)


if __name__ == "__main__":
    unittest.main()
