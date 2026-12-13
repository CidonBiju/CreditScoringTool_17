import random
import unittest

from metrics.financial_metrics import evaluate_payment_history

SEED = 0
RUNS = 1000
CODES = ["ON_TIME", "LATE_30", "LATE_60", "LATE_90", "MISSED", "DEFAULT",
         "NO_PAYMENT_DUE"]


class TestPaymentHistoryRandom(unittest.TestCase):
    """Random tests for evaluate_payment_history (US-M2-03).

    Inputs are picked uniformly from constrained ranges, with a fixed
    seed so every run uses the same inputs.
    """

    def setUp(self):
        self.rng = random.Random(SEED)

    def random_records(self):
        return [self.rng.choice(CODES)
                for _ in range(self.rng.randint(1, 100))]

    # Random testing: score is None or between 0 and 100
    def test_score_in_range(self):
        for _ in range(RUNS):
            score = evaluate_payment_history(
                self.random_records())["consistency_score"]
            self.assertTrue(score is None or 0 <= score <= 100)

    # Random testing: severe events equal MISSED + DEFAULT in 72 months
    def test_severe_count(self):
        for _ in range(RUNS):
            records = self.random_records()
            expected = sum(1 for r in records[:72]
                           if r in ("MISSED", "DEFAULT"))
            self.assertEqual(evaluate_payment_history(records)
                             ["severe_events"], expected)

    # Random testing: all ON_TIME always scores 100
    def test_all_on_time(self):
        for _ in range(RUNS):
            records = ["ON_TIME"] * self.rng.randint(1, 100)
            self.assertEqual(evaluate_payment_history(records)
                             ["consistency_score"], 100.0)

    # Random testing: records after month 72 never change the result
    def test_window_ignores_old(self):
        for _ in range(RUNS):
            recent = [self.rng.choice(CODES) for _ in range(72)]
            old = [self.rng.choice(CODES)
                   for _ in range(self.rng.randint(1, 30))]
            self.assertEqual(evaluate_payment_history(recent + old),
                             evaluate_payment_history(recent))

    # Random testing: an unknown code inside the window always raises
    def test_unknown_code_raises(self):
        for _ in range(RUNS):
            records = self.random_records()[:72]
            records[self.rng.randrange(len(records))] = "X" + str(
                self.rng.randint(0, 999))
            with self.assertRaises(ValueError):
                evaluate_payment_history(records)


if __name__ == "__main__":
    unittest.main()
