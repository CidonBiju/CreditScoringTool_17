import random
import unittest
from datetime import date, timedelta

from metrics.financial_metrics import calculate_credit_history_age

SEED = 0
RUNS = 1000
TODAY = date(2026, 11, 1)


class TestCreditHistoryAgeRandom(unittest.TestCase):
    """Random tests for calculate_credit_history_age (US-M2-04).

    Inputs are picked uniformly from constrained ranges, with a fixed
    seed so every run uses the same inputs.
    """

    def setUp(self):
        self.rng = random.Random(SEED)

    def random_open_account(self):
        opened = TODAY - timedelta(days=self.rng.randint(0, 9000))
        return {"id": "R", "opened": opened, "closed": None}

    # Random testing: average is never more than oldest
    def test_average_not_above_oldest(self):
        for _ in range(RUNS):
            accounts = [self.random_open_account()
                        for _ in range(self.rng.randint(1, 8))]
            result = calculate_credit_history_age(accounts, TODAY)
            self.assertLessEqual(result["average_months"],
                                 result["oldest_months"])

    # Random testing: results are never negative
    def test_never_negative(self):
        for _ in range(RUNS):
            accounts = [self.random_open_account()
                        for _ in range(self.rng.randint(1, 8))]
            result = calculate_credit_history_age(accounts, TODAY)
            self.assertGreaterEqual(result["oldest_months"], 0)
            self.assertGreaterEqual(result["average_months"], 0)

    # Random testing: thin file matches the rule
    def test_thin_file_rule(self):
        for _ in range(RUNS):
            accounts = [self.random_open_account()
                        for _ in range(self.rng.randint(1, 8))]
            result = calculate_credit_history_age(accounts, TODAY)
            expected = len(accounts) < 3 or result["oldest_months"] < 6
            self.assertEqual(result["thin_file"], expected)

    # Random testing: any future open date raises
    def test_future_dates_raise(self):
        for _ in range(RUNS):
            opened = TODAY + timedelta(days=self.rng.randint(1, 3000))
            with self.assertRaises(ValueError):
                calculate_credit_history_age(
                    [{"id": "R", "opened": opened, "closed": None}], TODAY)

    # Random testing: closing over 73 months ago always drops the account
    def test_old_closed_always_dropped(self):
        for _ in range(RUNS):
            closed = TODAY - timedelta(days=self.rng.randint(2260, 5000))
            opened = closed - timedelta(days=self.rng.randint(0, 3000))
            result = calculate_credit_history_age(
                [{"id": "R", "opened": opened, "closed": closed}], TODAY)
            self.assertEqual(result["oldest_months"], 0)


if __name__ == "__main__":
    unittest.main()
