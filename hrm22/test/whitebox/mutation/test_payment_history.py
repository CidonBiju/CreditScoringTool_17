import unittest

from metrics.financial_metrics import evaluate_payment_history


class TestPaymentHistoryMutation(unittest.TestCase):
    """Tests written to kill mutants of evaluate_payment_history
    (US-M2-03)."""

    # Kills COR mutant: not payment_records -> payment_records
    def test_empty_list(self):
        self.assertEqual(evaluate_payment_history([]),
                         {"consistency_score": None, "severe_events": 0})

    # Kills SVR mutant: [:72] -> [:73]
    def test_window_72(self):
        records = ["ON_TIME"] * 72 + ["MISSED"]
        self.assertEqual(evaluate_payment_history(records)
                         ["severe_events"], 0)

    # Kills SVR mutant: [:72] -> [:71]
    def test_window_71(self):
        records = ["ON_TIME"] * 71 + ["MISSED"]
        self.assertEqual(evaluate_payment_history(records)
                         ["severe_events"], 1)

    # Kills ROR mutant: month < 12 -> month <= 12
    def test_month_index_12(self):
        records = ["ON_TIME"] * 12 + ["LATE_60"]
        self.assertEqual(evaluate_payment_history(records)
                         ["consistency_score"], 96.0)

    # Kills ROR mutant: month < 12 -> month < 11
    def test_month_index_11(self):
        records = ["ON_TIME"] * 11 + ["LATE_60", "ON_TIME"]
        self.assertEqual(evaluate_payment_history(records)
                         ["consistency_score"], 92.0)

    # Kills SVR mutant: weight = 2 -> weight = 1
    def test_recent_weight(self):
        records = ["LATE_60"] + ["ON_TIME"] * 12
        self.assertEqual(evaluate_payment_history(records)
                         ["consistency_score"], 92.0)

    # Kills ROR mutant: == "NO_PAYMENT_DUE" -> != "NO_PAYMENT_DUE"
    def test_no_payment_due_skipped(self):
        self.assertEqual(evaluate_payment_history(["NO_PAYMENT_DUE",
                                                   "ON_TIME", "LATE_60"])
                         ["consistency_score"], 50.0)

    # Kills AOR mutant: earned += weight -> earned -= weight
    def test_on_time_earns(self):
        self.assertEqual(evaluate_payment_history(["ON_TIME", "ON_TIME"])
                         ["consistency_score"], 100.0)

    # Kills AOR mutant: weight / 2 -> weight * 2
    def test_late_30_half(self):
        self.assertEqual(evaluate_payment_history(["LATE_30"])
                         ["consistency_score"], 50.0)

    # Kills UOI mutant: severe += 1 -> severe -= 1
    def test_missed_counted(self):
        self.assertEqual(evaluate_payment_history(["MISSED", "DEFAULT"])
                         ["severe_events"], 2)

    # Kills SVR mutant: "DEFAULT" removed from severe codes
    def test_default_counted(self):
        self.assertEqual(evaluate_payment_history(["DEFAULT"])
                         ["severe_events"], 1)

    # Kills ROR mutant: not in (LATE_60, LATE_90) -> in
    def test_late_90_accepted(self):
        self.assertEqual(evaluate_payment_history(["LATE_90", "ON_TIME"])
                         ["consistency_score"], 50.0)

    # Kills SVR mutant: raise removed for unknown codes
    def test_unknown_raises(self):
        with self.assertRaises(ValueError):
            evaluate_payment_history(["LATE_120"])

    # Kills AOR mutant: possible += weight -> possible -= weight
    def test_possible_added(self):
        self.assertEqual(evaluate_payment_history(["ON_TIME", "LATE_30"])
                         ["consistency_score"], 75.0)

    # Kills ROR mutant: possible == 0 -> possible != 0
    def test_possible_zero(self):
        self.assertIsNone(evaluate_payment_history(["NO_PAYMENT_DUE"])
                          ["consistency_score"])

    # Kills AOR mutant: earned / possible -> possible / earned
    def test_division_order(self):
        self.assertEqual(evaluate_payment_history(["ON_TIME", "LATE_60",
                                                   "LATE_60", "LATE_60"])
                         ["consistency_score"], 25.0)

    # Kills SVR mutant: round(..., 2) -> round(..., 1)
    def test_two_decimal_places(self):
        records = ["LATE_30"] + ["ON_TIME"] * 11
        self.assertEqual(evaluate_payment_history(records)
                         ["consistency_score"], 95.83)


if __name__ == "__main__":
    unittest.main()
