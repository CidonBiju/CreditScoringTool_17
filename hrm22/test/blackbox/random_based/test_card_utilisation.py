import random
import unittest

from metrics.financial_metrics import analyse_card_utilisation

SEED = 0
RUNS = 1000


class TestCardUtilisationRandom(unittest.TestCase):
    """Random tests for analyse_card_utilisation (US-M2-05).

    Inputs are picked uniformly from constrained ranges, with a fixed
    seed so every run uses the same inputs.
    """

    def setUp(self):
        self.rng = random.Random(SEED)

    def random_cards(self):
        return [{"id": str(i), "balance": self.rng.uniform(0, 6000),
                 "limit": self.rng.uniform(1, 5000), "status": "open"}
                for i in range(self.rng.randint(1, 6))]

    # Random testing: counts are nested (over 100 <= over 75 <= over 30)
    def test_bands_are_nested(self):
        for _ in range(RUNS):
            result = analyse_card_utilisation(self.random_cards())
            self.assertLessEqual(result["over_limit"],
                                 result["cards_over_75"])
            self.assertLessEqual(result["cards_over_75"],
                                 result["cards_over_30"])

    # Random testing: highest matches the largest card percentage
    def test_highest_is_maximum(self):
        for _ in range(RUNS):
            cards = self.random_cards()
            expected = max(round(c["balance"] / c["limit"] * 100, 2)
                           for c in cards)
            self.assertEqual(analyse_card_utilisation(cards)["highest_pct"],
                             expected)

    # Random testing: counts never exceed the number of cards
    def test_counts_within_card_count(self):
        for _ in range(RUNS):
            cards = self.random_cards()
            result = analyse_card_utilisation(cards)
            self.assertLessEqual(result["cards_over_30"], len(cards))

    # Random testing: closed cards never change the result
    def test_closed_cards_ignored(self):
        for _ in range(RUNS):
            cards = self.random_cards()
            closed = [dict(c, status="closed") for c in self.random_cards()]
            self.assertEqual(analyse_card_utilisation(cards + closed),
                             analyse_card_utilisation(cards))

    # Random testing: single maxed only with one card above 90
    def test_single_maxed_rule(self):
        for _ in range(RUNS):
            cards = self.random_cards()
            result = analyse_card_utilisation(cards)
            expected = len(cards) == 1 and result["highest_pct"] > 90
            self.assertEqual(result["single_card_maxed"], expected)


if __name__ == "__main__":
    unittest.main()
