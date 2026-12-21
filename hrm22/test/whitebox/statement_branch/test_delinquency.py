import unittest

from metrics.financial_metrics import detect_delinquency_patterns

NONE = {"longest_late_streak": 0, "months_since_last_late": None,
        "recovered": False, "repeat_serious": False}


class TestDelinquencyStatementBranch(unittest.TestCase):
    """Minimal test set giving 100% statement and branch coverage of
    detect_delinquency_patterns (US-M2-06)."""

    # Branch: empty list returns early
    def test_empty(self):
        self.assertEqual(detect_delinquency_patterns([]), NONE)

    # Branches: every status branch, streak growth and reset, serious
    # count, first-late capture, recovered False and repeat serious True
    def test_every_loop_branch(self):
        records = ["LATE_90", "NO_PAYMENT_DUE", "DEFAULT", "ON_TIME",
                   "LATE_30"]
        self.assertEqual(detect_delinquency_patterns(records),
                         {"longest_late_streak": 2,
                          "months_since_last_late": 0,
                          "recovered": False, "repeat_serious": True})

    # Branch: recovered True and repeat serious False
    def test_recovered(self):
        records = ["ON_TIME"] * 6 + ["LATE_30"]
        self.assertEqual(detect_delinquency_patterns(records),
                         {"longest_late_streak": 1,
                          "months_since_last_late": 6,
                          "recovered": True, "repeat_serious": False})

    # Branch: unknown status raises
    def test_unknown(self):
        with self.assertRaises(ValueError):
            detect_delinquency_patterns(["PAID"])

    # Branch: never late
    def test_never_late(self):
        self.assertEqual(detect_delinquency_patterns(["ON_TIME"]), NONE)


if __name__ == "__main__":
    unittest.main()
