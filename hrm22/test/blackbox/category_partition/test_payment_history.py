import unittest

from metrics.financial_metrics import evaluate_payment_history


class TestPaymentHistoryCategoryPartition(unittest.TestCase):
    """Category partition tests for evaluate_payment_history (US-M2-03).

    Test frames come from payment_history.tsl in this folder.
    """

    # Equivalence partition: empty list
    def test_empty_list(self):
        self.assertEqual(evaluate_payment_history([]),
                         {"consistency_score": None, "severe_events": 0})

    # Equivalence partition: all on time (acceptance criterion 1)
    def test_all_on_time(self):
        self.assertEqual(evaluate_payment_history(["ON_TIME"] * 12),
                         {"consistency_score": 100.0, "severe_events": 0})

    # Equivalence partition: one LATE_30 (acceptance criterion 2)
    def test_one_late_30(self):
        records = ["LATE_30"] + ["ON_TIME"] * 11
        self.assertEqual(evaluate_payment_history(records)
                         ["consistency_score"], 95.83)

    # Equivalence partition: older MISSED (acceptance criterion 3)
    def test_older_missed(self):
        records = ["ON_TIME"] * 23 + ["MISSED"]
        self.assertEqual(evaluate_payment_history(records),
                         {"consistency_score": 97.22, "severe_events": 1})

    # Equivalence partition: only NO_PAYMENT_DUE (acceptance criterion 4)
    def test_only_no_payment_due(self):
        result = evaluate_payment_history(["NO_PAYMENT_DUE"] * 6)
        self.assertIsNone(result["consistency_score"])

    # Equivalence partition: unknown code (acceptance criterion 5)
    def test_unknown_code_raises(self):
        with self.assertRaises(ValueError):
            evaluate_payment_history(["PAID"])

    # Equivalence partition: LATE_60 and LATE_90 earn nothing
    def test_late_60(self):
        self.assertEqual(evaluate_payment_history(["LATE_60"])
                         ["consistency_score"], 0.0)

    def test_late_90(self):
        self.assertEqual(evaluate_payment_history(["LATE_90"])
                         ["consistency_score"], 0.0)

    # Equivalence partition: DEFAULT is a severe event
    def test_default(self):
        self.assertEqual(evaluate_payment_history(["DEFAULT", "ON_TIME"]),
                         {"consistency_score": 50.0, "severe_events": 1})

    # Boundary value: month 12 (index 11) still has weight 2
    def test_month_12_weight_two(self):
        records = ["ON_TIME"] * 11 + ["MISSED"]
        self.assertEqual(evaluate_payment_history(records)
                         ["consistency_score"], 91.67)

    # Boundary value: month 13 (index 12) has weight 1
    def test_month_13_weight_one(self):
        records = ["ON_TIME"] * 12 + ["MISSED"]
        self.assertEqual(evaluate_payment_history(records)
                         ["consistency_score"], 96.0)

    # Boundary value: month 72 is the last one counted
    def test_month_72_counted(self):
        records = ["ON_TIME"] * 71 + ["MISSED"]
        self.assertEqual(evaluate_payment_history(records)["severe_events"],
                         1)

    # Boundary value: month 73 is ignored
    def test_month_73_ignored(self):
        records = ["ON_TIME"] * 72 + ["MISSED"]
        self.assertEqual(evaluate_payment_history(records),
                         {"consistency_score": 100.0, "severe_events": 0})

    # Equivalence partition: unknown code past month 72 is never read
    def test_unknown_code_outside_window(self):
        records = ["ON_TIME"] * 72 + ["PAID"]
        self.assertEqual(evaluate_payment_history(records)
                         ["consistency_score"], 100.0)

    # Equivalence partition: NO_PAYMENT_DUE skipped among real records
    def test_no_payment_due_skipped(self):
        records = ["NO_PAYMENT_DUE", "ON_TIME", "LATE_30"]
        self.assertEqual(evaluate_payment_history(records)
                         ["consistency_score"], 75.0)


if __name__ == "__main__":
    unittest.main()
