import unittest

from metrics.financial_metrics import detect_delinquency_patterns


class TestDelinquencyLoop(unittest.TestCase):
    """Simple loop tests for the records loop in detect_delinquency_patterns
    (US-M2-06)."""

    # Loop testing: skip the loop (0 iterations)
    def test_zero_iterations(self):
        self.assertEqual(detect_delinquency_patterns([])
                         ["longest_late_streak"], 0)

    # Loop testing: 1 iteration
    def test_one_iteration(self):
        self.assertEqual(detect_delinquency_patterns(["LATE_30"])
                         ["longest_late_streak"], 1)

    # Loop testing: 2 iterations
    def test_two_iterations(self):
        self.assertEqual(detect_delinquency_patterns(["LATE_30", "LATE_60"])
                         ["longest_late_streak"], 2)

    # Loop testing: m iterations (m = 12, one year of records)
    def test_m_iterations(self):
        records = ["ON_TIME"] * 9 + ["LATE_30"] * 3
        result = detect_delinquency_patterns(records)
        self.assertEqual((result["longest_late_streak"],
                          result["months_since_last_late"]), (3, 9))

    # Loop testing: n - 1, n and n + 1 iterations (n = 72, six years)
    def test_n_minus_one_iterations(self):
        self.assertEqual(detect_delinquency_patterns(["LATE_30"] * 71)
                         ["longest_late_streak"], 71)

    def test_n_iterations(self):
        self.assertEqual(detect_delinquency_patterns(["LATE_30"] * 72)
                         ["longest_late_streak"], 72)

    def test_n_plus_one_iterations(self):
        self.assertEqual(detect_delinquency_patterns(["LATE_30"] * 73)
                         ["longest_late_streak"], 73)

    # Loop testing: continue on the last iteration keeps the streak
    def test_continue_on_last_iteration(self):
        self.assertEqual(detect_delinquency_patterns(
            ["LATE_30", "LATE_30", "NO_PAYMENT_DUE"])["longest_late_streak"],
            2)


if __name__ == "__main__":
    unittest.main()
