import random
import unittest
from datetime import date, timedelta

from metrics.financial_metrics import assess_negative_records

SEED = 0
RUNS = 1000
TODAY = date(2026, 11, 1)
TYPES = ["CCJ", "DEFAULT", "IVA", "BANKRUPTCY"]


class TestNegativeRecordsRandom(unittest.TestCase):
    """Random tests for assess_negative_records (US-M2-07).

    Inputs are picked uniformly from constrained ranges, with a fixed
    seed so every run uses the same inputs.
    """

    def setUp(self):
        self.rng = random.Random(SEED)

    def random_record(self, max_days=4000):
        return {"type": self.rng.choice(TYPES),
                "date": TODAY - timedelta(days=self.rng.randint(0, max_days)),
                "satisfied": self.rng.random() < 0.5,
                "discharged": self.rng.random() < 0.5}

    def random_records(self):
        return [self.random_record()
                for _ in range(self.rng.randint(0, 10))]

    # Random testing: severity always between 0 and 4
    def test_severity_range(self):
        for _ in range(RUNS):
            result = assess_negative_records(self.random_records(), TODAY)
            self.assertTrue(0 <= result["max_severity"] <= 4)

    # Random testing: active count never exceeds the list length
    def test_active_count_bounded(self):
        for _ in range(RUNS):
            records = self.random_records()
            self.assertLessEqual(assess_negative_records(records, TODAY)
                                 ["active_count"], len(records))

    # Random testing: no active records means no label and no age
    def test_empty_result_consistent(self):
        for _ in range(RUNS):
            result = assess_negative_records(self.random_records(), TODAY)
            if result["active_count"] == 0:
                self.assertIsNone(result["most_severe_label"])
                self.assertIsNone(result["months_since_most_recent"])
            else:
                self.assertLess(result["months_since_most_recent"], 72)

    # Random testing: records under 2000 days (< 66 months) all count
    def test_recent_records_all_active(self):
        for _ in range(RUNS):
            records = [self.random_record(2000)
                       for _ in range(self.rng.randint(1, 10))]
            self.assertEqual(assess_negative_records(records, TODAY)
                             ["active_count"], len(records))

    # Random testing: any future-dated record raises
    def test_future_raises(self):
        for _ in range(RUNS):
            records = self.random_records()
            records.append({"type": self.rng.choice(TYPES),
                            "date": TODAY + timedelta(
                                days=self.rng.randint(1, 1000))})
            with self.assertRaises(ValueError):
                assess_negative_records(records, TODAY)


if __name__ == "__main__":
    unittest.main()
