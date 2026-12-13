import unittest

from metrics.financial_metrics import evaluate_payment_history


class TestPaymentHistoryConditions(unittest.TestCase):
    """Condition tests for evaluate_payment_history (US-M2-03)."""

    # Condition not payment_records: True
    def test_empty_true(self):
        self.assertIsNone(
            evaluate_payment_history([])["consistency_score"])

    # Condition not payment_records: False
    def test_empty_false(self):
        self.assertEqual(evaluate_payment_history(["ON_TIME"])
                         ["consistency_score"], 100.0)

    # Condition month < 12: True
    def test_recent_month_true(self):
        records = ["LATE_60"] + ["ON_TIME"] * 12
        self.assertEqual(evaluate_payment_history(records)
                         ["consistency_score"], 92.0)

    # Condition month < 12: False
    def test_recent_month_false(self):
        records = ["ON_TIME"] * 12 + ["LATE_60"]
        self.assertEqual(evaluate_payment_history(records)
                         ["consistency_score"], 96.0)

    # Condition status == NO_PAYMENT_DUE: True
    def test_no_payment_due_true(self):
        self.assertIsNone(evaluate_payment_history(["NO_PAYMENT_DUE"])
                          ["consistency_score"])

    # Condition status == NO_PAYMENT_DUE: False
    def test_no_payment_due_false(self):
        self.assertEqual(evaluate_payment_history(["LATE_90"])
                         ["consistency_score"], 0.0)

    # Condition status == ON_TIME: True
    def test_on_time_true(self):
        self.assertEqual(evaluate_payment_history(["ON_TIME", "LATE_60"])
                         ["consistency_score"], 50.0)

    # Condition status == ON_TIME: False
    def test_on_time_false(self):
        self.assertEqual(evaluate_payment_history(["LATE_60"])
                         ["consistency_score"], 0.0)

    # Condition status == LATE_30: True
    def test_late_30_true(self):
        self.assertEqual(evaluate_payment_history(["LATE_30"])
                         ["consistency_score"], 50.0)

    # Condition status == LATE_30: False
    def test_late_30_false(self):
        self.assertEqual(evaluate_payment_history(["LATE_90"])
                         ["consistency_score"], 0.0)

    # Condition status in (MISSED, DEFAULT): True
    def test_severe_true(self):
        self.assertEqual(evaluate_payment_history(["MISSED"])
                         ["severe_events"], 1)

    # Condition status in (MISSED, DEFAULT): False
    def test_severe_false(self):
        self.assertEqual(evaluate_payment_history(["LATE_60"])
                         ["severe_events"], 0)

    # Condition status not in (LATE_60, LATE_90): True
    def test_unknown_true(self):
        with self.assertRaises(ValueError):
            evaluate_payment_history(["PAID"])

    # Condition status not in (LATE_60, LATE_90): False
    def test_unknown_false(self):
        self.assertEqual(evaluate_payment_history(["LATE_60"])
                         ["consistency_score"], 0.0)

    # Condition possible == 0: True
    def test_possible_zero_true(self):
        self.assertEqual(evaluate_payment_history(["NO_PAYMENT_DUE"] * 3),
                         {"consistency_score": None, "severe_events": 0})

    # Condition possible == 0: False
    def test_possible_zero_false(self):
        self.assertEqual(evaluate_payment_history(["NO_PAYMENT_DUE",
                                                   "ON_TIME"])
                         ["consistency_score"], 100.0)


if __name__ == "__main__":
    unittest.main()
