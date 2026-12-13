import unittest

from metrics.financial_metrics import evaluate_payment_history


class TestPaymentHistoryStatementBranch(unittest.TestCase):
    """Minimal test set giving 100% statement and branch coverage of
    evaluate_payment_history (US-M2-03)."""

    # Branch: empty list returns early
    def test_empty(self):
        self.assertEqual(evaluate_payment_history([]),
                         {"consistency_score": None, "severe_events": 0})

    # Branches: every status branch and both weights in one run
    def test_every_loop_branch(self):
        records = (["ON_TIME", "LATE_30", "MISSED", "LATE_60",
                    "NO_PAYMENT_DUE"] + ["ON_TIME"] * 7 + ["DEFAULT"])
        self.assertEqual(evaluate_payment_history(records),
                         {"consistency_score": 73.91, "severe_events": 2})

    # Branch: unknown status raises
    def test_unknown(self):
        with self.assertRaises(ValueError):
            evaluate_payment_history(["PAID"])

    # Branch: nothing countable
    def test_nothing_countable(self):
        self.assertIsNone(evaluate_payment_history(["NO_PAYMENT_DUE"])
                          ["consistency_score"])


if __name__ == "__main__":
    unittest.main()
