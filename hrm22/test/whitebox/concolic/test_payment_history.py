import unittest

from metrics.financial_metrics import evaluate_payment_history

# Concolic testing: start from one concrete input, record its path
# condition, negate one condition, solve for a new input, and repeat
# until every branch has been explored.
# Each row: (iteration, condition negated, new concrete input, expected).
VALUE_ITERATIONS = [
    (1, "none (initial concrete input)", ["ON_TIME"] * 3,
     {"consistency_score": 100.0, "severe_events": 0}),
    (2, "R[0] = ON_TIME -> R[0] = LATE_30",
     ["LATE_30", "ON_TIME", "ON_TIME"],
     {"consistency_score": 83.33, "severe_events": 0}),
    (3, "R[0] = LATE_30 -> R[0] = MISSED",
     ["MISSED", "ON_TIME", "ON_TIME"],
     {"consistency_score": 66.67, "severe_events": 1}),
    (4, "R[0] severe -> R[0] = LATE_60",
     ["LATE_60", "ON_TIME", "ON_TIME"],
     {"consistency_score": 66.67, "severe_events": 0}),
    (5, "R[0] counted -> R[0] = NO_PAYMENT_DUE",
     ["NO_PAYMENT_DUE", "ON_TIME", "ON_TIME"],
     {"consistency_score": 100.0, "severe_events": 0}),
    (6, "month < 12 -> month >= 12 (late record in month 13)",
     ["ON_TIME"] * 12 + ["LATE_60"],
     {"consistency_score": 96.0, "severe_events": 0}),
    (7, "P != 0 -> P = 0", ["NO_PAYMENT_DUE"] * 3,
     {"consistency_score": None, "severe_events": 0}),
    (8, "len > 0 -> len = 0", [],
     {"consistency_score": None, "severe_events": 0}),
]

ERROR_ITERATIONS = [
    (9, "R[0] known -> R[0] unknown", ["PAID", "ON_TIME", "ON_TIME"]),
]


class TestPaymentHistoryConcolic(unittest.TestCase):
    """Concolic tests for evaluate_payment_history (US-M2-03)."""

    # Concolic testing: each new input returns the expected result
    def test_value_iterations(self):
        for step, negated, records, expected in VALUE_ITERATIONS:
            with self.subTest(iteration=step, negated=negated):
                self.assertEqual(evaluate_payment_history(records), expected)

    # Concolic testing: inputs that reach the error branch raise
    def test_error_iterations(self):
        for step, negated, records in ERROR_ITERATIONS:
            with self.subTest(iteration=step, negated=negated):
                with self.assertRaises(ValueError):
                    evaluate_payment_history(records)


if __name__ == "__main__":
    unittest.main()
