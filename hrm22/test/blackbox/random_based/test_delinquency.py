import random
import unittest

from metrics.financial_metrics import detect_delinquency_patterns

SEED = 0
RUNS = 1000
CODES = ["ON_TIME", "LATE_30", "LATE_60", "LATE_90", "MISSED", "DEFAULT",
         "NO_PAYMENT_DUE"]
LATE = ("LATE_30", "LATE_60", "LATE_90", "MISSED", "DEFAULT")


class TestDelinquencyRandom(unittest.TestCase):
    """Random tests for detect_delinquency_patterns (US-M2-06).

    Inputs are picked uniformly from constrained ranges, with a fixed
    seed so every run uses the same inputs.
    """

    def setUp(self):
        self.rng = random.Random(SEED)

    def random_records(self):
        return [self.rng.choice(CODES)
                for _ in range(self.rng.randint(1, 60))]

    # Random testing: streak never exceeds the number of late records
    def test_streak_within_late_count(self):
        for _ in range(RUNS):
            records = self.random_records()
            late = sum(1 for r in records if r in LATE)
            self.assertLessEqual(detect_delinquency_patterns(records)
                                 ["longest_late_streak"], late)

    # Random testing: months since last late is the first late index
    def test_months_since_last_late(self):
        for _ in range(RUNS):
            records = self.random_records()
            late = [i for i, r in enumerate(records) if r in LATE]
            expected = late[0] if late else None
            self.assertEqual(detect_delinquency_patterns(records)
                             ["months_since_last_late"], expected)

    # Random testing: repeat serious matches the serious count
    def test_repeat_serious(self):
        for _ in range(RUNS):
            records = self.random_records()
            serious = sum(1 for r in records if r in ("LATE_90", "DEFAULT"))
            self.assertEqual(detect_delinquency_patterns(records)
                             ["repeat_serious"], serious >= 2)

    # Random testing: recovered only when the last late is 6+ months ago
    def test_recovered_rule(self):
        for _ in range(RUNS):
            result = detect_delinquency_patterns(self.random_records())
            last = result["months_since_last_late"]
            self.assertEqual(result["recovered"],
                             last is not None and last >= 6)

    # Random testing: removing NO_PAYMENT_DUE never changes the streak
    def test_no_payment_due_neutral_for_streak(self):
        for _ in range(RUNS):
            records = self.random_records()
            cleaned = [r for r in records if r != "NO_PAYMENT_DUE"]
            self.assertEqual(
                detect_delinquency_patterns(records)["longest_late_streak"],
                detect_delinquency_patterns(cleaned)["longest_late_streak"])


if __name__ == "__main__":
    unittest.main()
