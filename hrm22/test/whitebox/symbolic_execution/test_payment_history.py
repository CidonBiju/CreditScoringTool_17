import unittest

from metrics.financial_metrics import evaluate_payment_history

# Symbolic input: a list R of status codes, newest first. For each
# month i (0 to 71) the weight is W = 2 if i < 12 else 1. Totals:
# E = earned, P = possible, S = severe events.
# The loop is unrolled for one record (i = 0, W = 2), then for records
# that reach i >= 12. Each row is one feasible path:
# (path id, path condition, concrete input, expected result).
ERROR_PATHS = [
    ("P1", "len = 1 and R[0] not a known code", ["PAID"]),
    ("P2", "len = 13 and R[12] not a known code (W = 1)",
     ["ON_TIME"] * 12 + ["PAID"]),
]

VALUE_PATHS = [
    ("P3", "len = 0", [], {"consistency_score": None, "severe_events": 0}),
    ("P4", "len = 1 and R[0] = NO_PAYMENT_DUE -> P = 0",
     ["NO_PAYMENT_DUE"], {"consistency_score": None, "severe_events": 0}),
    ("P5", "len = 1 and R[0] = ON_TIME -> E = 2, P = 2",
     ["ON_TIME"], {"consistency_score": 100.0, "severe_events": 0}),
    ("P6", "len = 1 and R[0] = LATE_30 -> E = 1, P = 2",
     ["LATE_30"], {"consistency_score": 50.0, "severe_events": 0}),
    ("P7", "len = 1 and R[0] in {MISSED, DEFAULT} -> E = 0, S = 1",
     ["MISSED"], {"consistency_score": 0.0, "severe_events": 1}),
    ("P8", "len = 1 and R[0] in {LATE_60, LATE_90} -> E = 0, S = 0",
     ["LATE_90"], {"consistency_score": 0.0, "severe_events": 0}),
    ("P9", "len = 13 and R[12] = LATE_30 (W = 1) -> E = 24.5, P = 25",
     ["ON_TIME"] * 12 + ["LATE_30"],
     {"consistency_score": 98.0, "severe_events": 0}),
    ("P10", "len > 72 -> only R[0..71] read",
     ["ON_TIME"] * 72 + ["DEFAULT"],
     {"consistency_score": 100.0, "severe_events": 0}),
]


class TestPaymentHistorySymbolic(unittest.TestCase):
    """Symbolic execution tests for evaluate_payment_history (US-M2-03)."""

    # Symbolic execution: every error path raises ValueError
    def test_error_paths(self):
        for path_id, condition, records in ERROR_PATHS:
            with self.subTest(path=path_id, condition=condition):
                with self.assertRaises(ValueError):
                    evaluate_payment_history(records)

    # Symbolic execution: every value path returns the expected result
    def test_value_paths(self):
        for path_id, condition, records, expected in VALUE_PATHS:
            with self.subTest(path=path_id, condition=condition):
                self.assertEqual(evaluate_payment_history(records), expected)


if __name__ == "__main__":
    unittest.main()
