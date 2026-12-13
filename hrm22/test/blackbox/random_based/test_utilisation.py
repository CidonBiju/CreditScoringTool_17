import random
import unittest

from metrics.financial_metrics import calculate_overall_utilisation

SEED = 0
RUNS = 1000
REVOLVING = ["credit_card", "store_card", "overdraft"]
OTHER = ["loan", "mortgage"]


class TestOverallUtilisationRandom(unittest.TestCase):
    """Random tests for calculate_overall_utilisation (US-M2-02).

    Inputs are picked uniformly from constrained ranges, with a fixed
    seed so every run uses the same inputs.
    """

    def setUp(self):
        self.rng = random.Random(SEED)

    def random_card(self):
        return {"id": "R", "type": self.rng.choice(REVOLVING),
                "balance": self.rng.uniform(0, 20000),
                "limit": self.rng.uniform(1, 20000), "status": "open"}

    # Random testing: valid open cards always give a value from 0 to 100
    def test_result_in_range(self):
        for _ in range(RUNS):
            cards = [self.random_card()
                     for _ in range(self.rng.randint(1, 6))]
            value = calculate_overall_utilisation(cards)["utilisation"]
            self.assertTrue(0 <= value <= 100)

    # Random testing: result matches balance / limit formula
    def test_matches_formula(self):
        for _ in range(RUNS):
            cards = [self.random_card()
                     for _ in range(self.rng.randint(1, 6))]
            balance = sum(c["balance"] for c in cards)
            limit = sum(c["limit"] for c in cards)
            expected = round(min(balance / limit * 100, 100.0), 2)
            self.assertEqual(
                calculate_overall_utilisation(cards)["utilisation"], expected)

    # Random testing: over-limit count matches cards with balance > limit
    def test_over_limit_count(self):
        for _ in range(RUNS):
            cards = [self.random_card()
                     for _ in range(self.rng.randint(1, 6))]
            expected = sum(1 for c in cards if c["balance"] > c["limit"])
            self.assertEqual(
                calculate_overall_utilisation(cards)["over_limit_accounts"],
                expected)

    # Random testing: only loans or mortgages always give None
    def test_non_revolving_gives_none(self):
        for _ in range(RUNS):
            accounts = [{"id": "R", "type": self.rng.choice(OTHER),
                         "balance": self.rng.uniform(0, 50000),
                         "limit": self.rng.uniform(1, 50000),
                         "status": "open"}
                        for _ in range(self.rng.randint(1, 6))]
            self.assertIsNone(
                calculate_overall_utilisation(accounts)["utilisation"])

    # Random testing: cards with non-positive limits always raise
    def test_invalid_limits_raise(self):
        for _ in range(RUNS):
            cards = self.random_card()
            cards["limit"] = self.rng.uniform(-20000, 0)
            with self.assertRaises(ValueError):
                calculate_overall_utilisation([cards])


if __name__ == "__main__":
    unittest.main()
