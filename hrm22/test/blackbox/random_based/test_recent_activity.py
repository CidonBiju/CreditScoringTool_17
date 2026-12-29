import random
import unittest
from datetime import date, timedelta

from metrics.financial_metrics import calculate_recent_credit_activity

SEED = 0
RUNS = 1000
TODAY = date(2026, 11, 1)


class TestRecentActivityRandom(unittest.TestCase):
    """Random tests for calculate_recent_credit_activity (US-M2-08).

    Inputs are picked uniformly from constrained ranges, with a fixed
    seed so every run uses the same inputs.
    """

    def setUp(self):
        self.rng = random.Random(SEED)

    def random_searches(self):
        return [{"date": TODAY - timedelta(days=self.rng.randint(0, 600)),
                 "kind": self.rng.choice(["hard", "soft"])}
                for _ in range(self.rng.randint(0, 15))]

    def random_accounts(self):
        return [{"opened": None if self.rng.random() < 0.2 else
                 TODAY - timedelta(days=self.rng.randint(0, 1000))}
                for _ in range(self.rng.randint(0, 8))]

    # Random testing: 6-month count never exceeds 12-month count
    def test_six_within_twelve(self):
        for _ in range(RUNS):
            result = calculate_recent_credit_activity(
                self.random_searches(), [], TODAY)
            self.assertLessEqual(result["hard_searches_6m"],
                                 result["hard_searches_12m"])

    # Random testing: 12-month count never exceeds hard searches given
    def test_twelve_within_hard(self):
        for _ in range(RUNS):
            searches = self.random_searches()
            hard = sum(1 for s in searches if s["kind"] == "hard")
            self.assertLessEqual(calculate_recent_credit_activity(
                searches, [], TODAY)["hard_searches_12m"], hard)

    # Random testing: input order does not change the result
    def test_order_independent(self):
        for _ in range(RUNS):
            searches = self.random_searches()
            shuffled = searches[:]
            self.rng.shuffle(shuffled)
            self.assertEqual(
                calculate_recent_credit_activity(searches, [], TODAY),
                calculate_recent_credit_activity(shuffled, [], TODAY))

    # Random testing: soft searches never change the counts
    def test_soft_ignored(self):
        for _ in range(RUNS):
            searches = self.random_searches()
            hard_only = [s for s in searches if s["kind"] == "hard"]
            self.assertEqual(
                calculate_recent_credit_activity(searches, [], TODAY),
                calculate_recent_credit_activity(hard_only, [], TODAY))

    # Random testing: new accounts never exceed accounts with a date
    def test_new_accounts_bounded(self):
        for _ in range(RUNS):
            accounts = self.random_accounts()
            dated = sum(1 for a in accounts if a["opened"] is not None)
            self.assertLessEqual(calculate_recent_credit_activity(
                [], accounts, TODAY)["new_accounts_6m"], dated)

    # Random testing: searches over 400 days old are all ignored
    def test_old_searches_ignored(self):
        for _ in range(RUNS):
            searches = [{"date": TODAY - timedelta(
                days=self.rng.randint(400, 3000)), "kind": "hard"}
                for _ in range(self.rng.randint(1, 10))]
            self.assertEqual(calculate_recent_credit_activity(
                searches, [], TODAY)["hard_searches_12m"], 0)


if __name__ == "__main__":
    unittest.main()
