import unittest

from metrics.financial_metrics import evaluate_payment_history


class TestPaymentHistoryLoop(unittest.TestCase):
    """Simple loop tests for the records loop in evaluate_payment_history
    (US-M2-03). The loop runs at most n = 72 times."""

    # Loop testing: skip the loop (0 iterations)
    def test_zero_iterations(self):
        self.assertIsNone(
            evaluate_payment_history([])["consistency_score"])

    # Loop testing: 1 iteration
    def test_one_iteration(self):
        self.assertEqual(evaluate_payment_history(["LATE_30"])
                         ["consistency_score"], 50.0)

    # Loop testing: 2 iterations
    def test_two_iterations(self):
        self.assertEqual(evaluate_payment_history(["LATE_30", "ON_TIME"])
                         ["consistency_score"], 75.0)

    # Loop testing: m iterations (m = 24, two years of records)
    def test_m_iterations(self):
        records = ["ON_TIME"] * 23 + ["MISSED"]
        self.assertEqual(evaluate_payment_history(records)
                         ["consistency_score"], 97.22)

    # Loop testing: n - 1 iterations (71)
    def test_n_minus_one_iterations(self):
        records = ["ON_TIME"] * 70 + ["MISSED"]
        self.assertEqual(evaluate_payment_history(records),
                         {"consistency_score": 98.8, "severe_events": 1})

    # Loop testing: n iterations (72)
    def test_n_iterations(self):
        records = ["ON_TIME"] * 71 + ["MISSED"]
        self.assertEqual(evaluate_payment_history(records),
                         {"consistency_score": 98.81, "severe_events": 1})

    # Loop testing: n + 1 records still gives n iterations
    def test_n_plus_one_records(self):
        records = ["ON_TIME"] * 72 + ["MISSED"]
        self.assertEqual(evaluate_payment_history(records),
                         {"consistency_score": 100.0, "severe_events": 0})

    # Loop testing: continue on the last iteration keeps earlier totals
    def test_continue_on_last_iteration(self):
        self.assertEqual(evaluate_payment_history(["ON_TIME",
                                                   "NO_PAYMENT_DUE"])
                         ["consistency_score"], 100.0)


if __name__ == "__main__":
    unittest.main()
